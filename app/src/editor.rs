use crate::automata_window::AutomataWindow;
use crate::bridge::{MatchResult, PythonBridge, TextStatsResponse};
use eframe::egui;
use egui::text::{LayoutJob, TextFormat};
use std::fs;
use std::path::PathBuf;
use std::process::Command;

const REGEX_PRESETS: &[(&str, &str)] = &[
    ("Email", r"[\w.-]+@[\w.-]+"),
    ("Số", r"\d+"),
    ("Ngày dd-mm-yy", r"\d\d-\d\d-\d\d"),
    ("Từ viết hoa đầu", r"[A-Z][a-z]*"),
    ("Từ dài 5 ký tự", r"\w\w\w\w\w"),
];

const EMPTY_PATTERN_ERR: &str = "Vui lòng nhập biểu thức chính quy.";

#[derive(Clone, Copy)]
enum PendingAction {
    NewFile,
    OpenFile,
    CloseApp,
}

pub struct RegexEditorApp {
    bridge: PythonBridge,
    text: String,
    pattern: String,
    replacement: String,
    minimize: bool,
    matches: Vec<MatchResult>,
    current_match_idx: Option<usize>,
    pending_focus_match: bool,
    pending_focus_regex: bool,
    current_file: Option<PathBuf>,
    is_dirty: bool,
    pending_action: Option<PendingAction>,
    allow_close: bool,
    status_message: String,
    error_message: Option<String>,
    text_stats: TextStatsResponse,
    automata_window: AutomataWindow,
    fonts_configured: bool,
}

impl RegexEditorApp {
    pub fn new() -> Self {
        Self {
            bridge: PythonBridge::new(),
            text: String::new(),
            pattern: String::new(),
            replacement: String::new(),
            minimize: true,
            matches: Vec::new(),
            current_match_idx: None,
            pending_focus_match: false,
            pending_focus_regex: false,
            current_file: None,
            is_dirty: false,
            pending_action: None,
            allow_close: false,
            status_message: "Sẵn sàng".to_string(),
            error_message: None,
            text_stats: TextStatsResponse::default(),
            automata_window: AutomataWindow::new(),
            fonts_configured: false,
        }
    }

    fn clear_matches(&mut self) {
        self.matches.clear();
        self.current_match_idx = None;
        self.pending_focus_match = false;
    }

    fn refresh_text_stats(&mut self) {
        self.text_stats = if self.text.is_empty() {
            TextStatsResponse::default()
        } else {
            self.bridge.stats(&self.text).unwrap_or(self.text_stats)
        };
    }

    fn select_match(&mut self, idx: usize) {
        let Some(m) = self.matches.get(idx) else { return };
        self.current_match_idx = Some(idx);
        self.pending_focus_match = true;
        self.error_message = None;
        self.status_message = format!(
            "Đang chọn kết quả {}/{} (dòng {}, cột {})",
            idx + 1,
            self.matches.len(),
            m.line,
            m.col
        );
    }

    fn run_search(&mut self) {
        if self.pattern.is_empty() {
            self.clear_matches();
            self.error_message = Some(EMPTY_PATTERN_ERR.to_string());
            return;
        }
        match self.bridge.search(&self.pattern, &self.text, self.minimize) {
            Ok(resp) => {
                self.matches = resp.matches;
                self.current_match_idx = (!self.matches.is_empty()).then_some(0);
                self.pending_focus_match = !self.matches.is_empty();
                self.error_message = None;
                self.status_message = format!("Tìm thấy {} kết quả", resp.count);
            }
            Err(err) => {
                self.clear_matches();
                self.error_message = Some(err);
            }
        }
    }

    fn find_next(&mut self) {
        if self.matches.is_empty() {
            self.run_search();
            return;
        }
        let next = self
            .current_match_idx
            .map_or(0, |i| (i + 1) % self.matches.len());
        self.select_match(next);
    }

    fn replace_current(&mut self) {
        if self.matches.is_empty() {
            self.run_search();
            if self.matches.is_empty() {
                return;
            }
        }
        let idx = self
            .current_match_idx
            .unwrap_or(0)
            .min(self.matches.len().saturating_sub(1));
        match self.bridge.replace_one(
            &self.pattern,
            &self.text,
            &self.replacement,
            idx,
            self.minimize,
        ) {
            Ok(resp) => {
                if resp.text != self.text {
                    self.is_dirty = true;
                }
                self.text = resp.text;
                self.refresh_text_stats();
                self.error_message = None;
                self.run_search();
                if !self.matches.is_empty() {
                    self.current_match_idx = Some(idx.min(self.matches.len() - 1));
                }
                self.status_message = format!("Đã thay thế {} kết quả", resp.count);
            }
            Err(err) => self.error_message = Some(err),
        }
    }

    fn replace_all(&mut self) {
        if self.pattern.is_empty() {
            self.error_message = Some(EMPTY_PATTERN_ERR.to_string());
            return;
        }
        match self.bridge.replace_all(&self.pattern, &self.text, &self.replacement, self.minimize) {
            Ok(resp) => {
                if resp.text != self.text {
                    self.is_dirty = true;
                }
                self.text = resp.text;
                self.refresh_text_stats();
                self.clear_matches();
                self.error_message = None;
                self.status_message = format!("Đã thay thế tất cả ({} kết quả)", resp.count);
            }
            Err(err) => self.error_message = Some(err),
        }
    }

    fn open_automata_window(&mut self) {
        if self.pattern.is_empty() {
            self.error_message = Some(EMPTY_PATTERN_ERR.to_string());
            return;
        }
        let res = self.bridge.automata(&self.pattern);
        self.error_message = res.as_ref().err().cloned();
        self.automata_window.open(self.pattern.clone(), res);
    }

    fn request_action(&mut self, action: PendingAction) {
        if self.is_dirty {
            self.pending_action = Some(action);
        } else {
            match action {
                PendingAction::NewFile => self.new_file_immediate(),
                PendingAction::OpenFile => self.open_file(),
                PendingAction::CloseApp => {}
            }
        }
    }

    fn new_file_immediate(&mut self) {
        self.text.clear();
        self.text_stats = TextStatsResponse::default();
        self.clear_matches();
        self.current_file = None;
        self.is_dirty = false;
        self.error_message = None;
        self.status_message = "Đã tạo tệp mới".to_string();
    }

    fn open_file(&mut self) {
        let Some(path) = rfd::FileDialog::new()
            .add_filter("Tệp văn bản (*.txt)", &["txt"])
            .pick_file()
        else {
            return;
        };
        match fs::read_to_string(&path) {
            Ok(content) => {
                self.text = content;
                self.refresh_text_stats();
                self.clear_matches();
                self.is_dirty = false;
                self.error_message = None;
                self.status_message = format!("Đã mở tệp: {}", path.display());
                self.current_file = Some(path);
            }
            Err(err) => self.error_message = Some(format!("Không thể mở tệp UTF-8: {err}")),
        }
    }

    fn write_to_path(&mut self, path: PathBuf) -> bool {
        match fs::write(&path, &self.text) {
            Ok(()) => {
                self.is_dirty = false;
                self.error_message = None;
                self.status_message = format!("Đã lưu tệp: {}", path.display());
                self.current_file = Some(path);
                true
            }
            Err(err) => {
                self.error_message = Some(format!("Không thể lưu tệp: {err}"));
                false
            }
        }
    }

    fn save_file(&mut self) -> bool {
        if let Some(path) = self.current_file.clone() {
            self.write_to_path(path)
        } else {
            self.save_file_as()
        }
    }

    fn save_file_as(&mut self) -> bool {
        let name = self
            .current_file
            .as_ref()
            .and_then(|p| p.file_name())
            .and_then(|n| n.to_str())
            .unwrap_or("van_ban.txt");
        let Some(path) = rfd::FileDialog::new()
            .add_filter("Tệp văn bản (*.txt)", &["txt"])
            .set_file_name(name)
            .save_file()
        else {
            return false;
        };
        self.write_to_path(path)
    }

    fn handle_shortcuts(&mut self, ctx: &egui::Context) {
        if self.pending_action.is_some() {
            return;
        }
        let open_sc = egui::KeyboardShortcut::new(egui::Modifiers::COMMAND, egui::Key::O);
        let save_sc = egui::KeyboardShortcut::new(egui::Modifiers::COMMAND, egui::Key::S);
        let find_sc = egui::KeyboardShortcut::new(egui::Modifiers::COMMAND, egui::Key::F);
        let (do_open, do_save, do_find, do_next) = ctx.input_mut(|i| {
            (
                i.consume_shortcut(&open_sc),
                i.consume_shortcut(&save_sc),
                i.consume_shortcut(&find_sc),
                i.consume_key(egui::Modifiers::NONE, egui::Key::F3),
            )
        });
        if do_open {
            self.request_action(PendingAction::OpenFile);
        }
        if do_save {
            self.save_file();
        }
        if do_find {
            self.pending_focus_regex = true;
        }
        if do_next {
            self.find_next();
        }
    }

    fn render_unsaved_dialog(&mut self, ctx: &egui::Context) {
        let Some(action) = self.pending_action else { return };
        let desc = match action {
            PendingAction::NewFile => "tạo tệp mới",
            PendingAction::OpenFile => "mở tệp khác",
            PendingAction::CloseApp => "đóng ứng dụng",
        };
        let mut choice = None;
        egui::Window::new("Cảnh báo chưa lưu")
            .collapsible(false)
            .resizable(false)
            .anchor(egui::Align2::CENTER_CENTER, [0.0, 0.0])
            .show(ctx, |ui| {
                ui.label(format!(
                    "Văn bản hiện tại có thay đổi chưa được lưu. Bạn có muốn lưu trước khi {desc} không?"
                ));
                ui.add_space(10.0);
                ui.horizontal(|ui| {
                    if ui.button("Lưu và tiếp tục").clicked() {
                        choice = Some("save");
                    }
                    if ui.button("Không lưu").clicked() {
                        choice = Some("discard");
                    }
                    if ui.button("Hủy").clicked() {
                        choice = Some("cancel");
                    }
                });
            });

        let proceed = match choice {
            Some("save") => self.save_file(),
            Some("discard") => true,
            Some("cancel") => {
                self.pending_action = None;
                false
            }
            _ => false,
        };
        if proceed {
            self.pending_action = None;
            match action {
                PendingAction::NewFile => self.new_file_immediate(),
                PendingAction::OpenFile => self.open_file(),
                PendingAction::CloseApp => {
                    self.allow_close = true;
                    ctx.send_viewport_cmd(egui::ViewportCommand::Close);
                }
            }
        }
    }

    fn render_top_controls(&mut self, ui: &mut egui::Ui) {
        ui.horizontal_wrapped(|ui| {
            if ui.button("Tệp mới").clicked() {
                self.request_action(PendingAction::NewFile);
            }
            if ui.button("Mở tệp (.txt)").on_hover_text("Ctrl+O").clicked() {
                self.request_action(PendingAction::OpenFile);
            }
            if ui.button("Lưu tệp (.txt)").on_hover_text("Ctrl+S").clicked() {
                self.save_file();
            }
            if ui.button("Lưu thành...").clicked() {
                self.save_file_as();
            }
            ui.separator();
            if ui.button("Xem bảng Automata").clicked() {
                self.open_automata_window();
            }
            ui.checkbox(&mut self.minimize, "Tối tiểu hóa DFA");
        });

        ui.add_space(4.0);
        ui.horizontal_wrapped(|ui| {
            ui.label("Regex:");
            let regex_resp = ui.add(
                egui::TextEdit::singleline(&mut self.pattern)
                    .id(egui::Id::new("regex_pattern_input"))
                    .hint_text("Ví dụ: (a|b)*abb hoặc \\d+ (Ctrl+F)")
                    .desired_width(240.0),
            );
            if self.pending_focus_regex {
                self.pending_focus_regex = false;
                regex_resp.request_focus();
            }
            if regex_resp.lost_focus() && ui.input(|i| i.key_pressed(egui::Key::Enter)) {
                self.run_search();
            }

            let mut selected_preset = None;
            egui::ComboBox::from_id_salt("regex_presets_combo")
                .selected_text("Mẫu regex...")
                .show_ui(ui, |ui| {
                    for &(label, pat) in REGEX_PRESETS {
                        if ui
                            .selectable_label(self.pattern == pat, format!("{label} ({pat})"))
                            .clicked()
                        {
                            selected_preset = Some((label, pat));
                        }
                    }
                });
            if let Some((label, pat)) = selected_preset {
                self.pattern = pat.to_string();
                self.error_message = None;
                if self.text.is_empty() {
                    self.clear_matches();
                    self.status_message = format!("Đã chọn mẫu: {label}");
                } else {
                    self.run_search();
                }
            }

            if ui.button("Tìm").clicked() {
                self.run_search();
            }
            if ui.button("Find Next").on_hover_text("F3").clicked() {
                self.find_next();
            }
        });

        ui.add_space(4.0);
        ui.horizontal_wrapped(|ui| {
            ui.label("Thay thế:");
            ui.add(
                egui::TextEdit::singleline(&mut self.replacement)
                    .hint_text("Chuỗi thay thế (văn bản thuần)")
                    .desired_width(240.0),
            );
            if ui.button("Replace").clicked() {
                self.replace_current();
            }
            if ui.button("Replace All").clicked() {
                self.replace_all();
            }
        });
    }

    fn render_editor(&mut self, ui: &mut egui::Ui) {
        let matches = self.matches.clone();
        let selected_idx = self.current_match_idx;
        let mut layouter = move |ui: &egui::Ui, string: &str, wrap_width: f32| {
            let font_id = egui::TextStyle::Monospace.resolve(ui.style());
            let job = build_highlight_job(
                string,
                &matches,
                selected_idx,
                font_id,
                ui.visuals().text_color(),
                wrap_width,
            );
            ui.fonts(|f| f.layout_job(job))
        };

        egui::ScrollArea::vertical()
            .id_salt("editor_scroll")
            .auto_shrink([false, false])
            .show(ui, |ui| {
                let mut output = egui::TextEdit::multiline(&mut self.text)
                    .id(egui::Id::new("regex_text_editor"))
                    .font(egui::TextStyle::Monospace)
                    .desired_width(f32::INFINITY)
                    .min_size(ui.available_size())
                    .layouter(&mut layouter)
                    .show(ui);

                if output.response.changed() {
                    self.is_dirty = true;
                    self.clear_matches();
                    self.refresh_text_stats();
                } else if self.pending_focus_match {
                    self.pending_focus_match = false;
                    if let Some(m) = self.current_match_idx.and_then(|i| self.matches.get(i)) {
                        let start_c = egui::text::CCursor::new(m.start);
                        let end_c = egui::text::CCursor::new(m.end);
                        output
                            .state
                            .cursor
                            .set_char_range(Some(egui::text::CCursorRange::two(start_c, end_c)));
                        output.state.store(ui.ctx(), output.response.id);
                        output.response.request_focus();

                        let r0 = output.galley.pos_from_cursor(&output.galley.from_ccursor(start_c));
                        let r1 = output.galley.pos_from_cursor(&output.galley.from_ccursor(end_c));
                        ui.scroll_to_rect(
                            r0.union(r1).translate(output.galley_pos.to_vec2()).expand(24.0),
                            Some(egui::Align::Center),
                        );
                    }
                }
            });
    }

    fn render_results_panel(&mut self, ui: &mut egui::Ui) {
        ui.heading(format!("Kết quả tìm kiếm ({})", self.matches.len()));
        ui.separator();
        if self.matches.is_empty() {
            ui.label("Chưa có kết quả khớp.");
            return;
        }

        let mut clicked_idx = None;
        egui::ScrollArea::vertical()
            .id_salt("results_list_scroll")
            .auto_shrink([false, false])
            .show(ui, |ui| {
                egui::Grid::new("results_table_grid")
                    .num_columns(4)
                    .striped(true)
                    .spacing([8.0, 4.0])
                    .show(ui, |ui| {
                        for h in ["#", "Dòng", "Cột", "Nội dung khớp"] {
                            ui.strong(h);
                        }
                        ui.end_row();
                        for (idx, m) in self.matches.iter().enumerate() {
                            let sel = self.current_match_idx == Some(idx);
                            let hit = ui.selectable_label(sel, (idx + 1).to_string()).clicked()
                                | ui.selectable_label(sel, m.line.to_string()).clicked()
                                | ui.selectable_label(sel, m.col.to_string()).clicked()
                                | ui.selectable_label(
                                    sel,
                                    egui::RichText::new(format_match_preview(&m.text, 40)).monospace(),
                                )
                                .clicked();
                            if hit {
                                clicked_idx = Some(idx);
                            }
                            ui.end_row();
                        }
                    });
            });
        if let Some(idx) = clicked_idx {
            self.select_match(idx);
        }
    }

    fn render_status_bar(&self, ui: &mut egui::Ui) {
        let (line, col) = self
            .current_match_idx
            .and_then(|i| self.matches.get(i))
            .map_or((1, 1), |m| (m.line, m.col));
        let file_label = self
            .current_file
            .as_ref()
            .and_then(|p| p.file_name())
            .and_then(|n| n.to_str())
            .unwrap_or("Chưa đặt tên");

        ui.horizontal_wrapped(|ui| {
            if self.is_dirty {
                ui.colored_label(
                    egui::Color32::from_rgb(200, 120, 0),
                    format!("{file_label} (chưa lưu)"),
                );
            } else {
                ui.label(file_label);
            }
            ui.separator();
            ui.label(format!("{} kết quả, dòng {line} cột {col}", self.matches.len()));
            ui.separator();
            ui.label(format!(
                "{} dòng, {} từ, {} ký tự",
                self.text_stats.lines, self.text_stats.words, self.text_stats.chars
            ));
            ui.separator();
            if let Some(err) = &self.error_message {
                ui.colored_label(egui::Color32::from_rgb(200, 40, 40), err);
            } else {
                ui.label(&self.status_message);
            }
        });
    }
}

fn find_font_bytes(candidates: &[&str], fc_query: &str) -> Option<Vec<u8>> {
    for path in candidates {
        if let Ok(bytes) = fs::read(path) {
            return Some(bytes);
        }
    }
    let out = Command::new("fc-match")
        .args(["-f", "%{file}", fc_query])
        .output()
        .ok()?;
    out.status
        .success()
        .then(|| fs::read(String::from_utf8_lossy(&out.stdout).trim()).ok())
        .flatten()
}

fn configure_vietnamese_fonts(ctx: &egui::Context) {
    let mut fonts = egui::FontDefinitions::default();
    let sans_candidates = [
        "/usr/share/fonts/noto/NotoSans-Regular.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
        "/usr/share/fonts/liberation-fonts/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/TTF/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ];
    let mono_candidates = [
        "/usr/share/fonts/noto/NotoSansMono-Regular.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansMono-Regular.ttf",
        "/usr/share/fonts/liberation-fonts/LiberationMono-Regular.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
        "/usr/share/fonts/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/TTF/DejaVuSansMono.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    ];

    let has_sans = if let Some(bytes) = find_font_bytes(&sans_candidates, "sans-serif:lang=vi:charset=1ec7") {
        fonts.font_data.insert("vn_sans".into(), egui::FontData::from_owned(bytes));
        if let Some(fam) = fonts.families.get_mut(&egui::FontFamily::Proportional) {
            fam.insert(0, "vn_sans".into());
        }
        true
    } else {
        false
    };

    if let Some(bytes) = find_font_bytes(&mono_candidates, "monospace:lang=vi:charset=1ec7") {
        fonts.font_data.insert("vn_mono".into(), egui::FontData::from_owned(bytes));
        if let Some(fam) = fonts.families.get_mut(&egui::FontFamily::Monospace) {
            fam.insert(0, "vn_mono".into());
        }
    }
    if has_sans {
        if let Some(fam) = fonts.families.get_mut(&egui::FontFamily::Monospace) {
            fam.push("vn_sans".into());
        }
    }
    ctx.set_fonts(fonts);
}

impl eframe::App for RegexEditorApp {
    fn update(&mut self, ctx: &egui::Context, _frame: &mut eframe::Frame) {
        if !self.fonts_configured {
            configure_vietnamese_fonts(ctx);
            self.fonts_configured = true;
        }
        if ctx.input(|i| i.viewport().close_requested()) && self.is_dirty && !self.allow_close {
            ctx.send_viewport_cmd(egui::ViewportCommand::CancelClose);
            self.pending_action = Some(PendingAction::CloseApp);
        }

        self.handle_shortcuts(ctx);
        egui::TopBottomPanel::top("toolbar").show(ctx, |ui| {
            ui.add_space(4.0);
            self.render_top_controls(ui);
            ui.add_space(4.0);
        });
        egui::TopBottomPanel::bottom("status_bar").show(ctx, |ui| {
            ui.add_space(2.0);
            self.render_status_bar(ui);
            ui.add_space(2.0);
        });
        egui::SidePanel::right("results_panel")
            .resizable(true)
            .default_width(280.0)
            .min_width(180.0)
            .show(ctx, |ui| self.render_results_panel(ui));
        egui::CentralPanel::default().show(ctx, |ui| self.render_editor(ui));

        self.automata_window.show(ctx);
        self.render_unsaved_dialog(ctx);
    }
}

fn build_highlight_job(
    text: &str,
    matches: &[MatchResult],
    selected_idx: Option<usize>,
    font_id: egui::FontId,
    default_color: egui::Color32,
    wrap_width: f32,
) -> LayoutJob {
    let mut job = LayoutJob::default();
    job.wrap.max_width = wrap_width;
    let normal = TextFormat { font_id: font_id.clone(), color: default_color, ..Default::default() };

    if matches.is_empty() {
        job.append(text, 0.0, normal);
        return job;
    }

    let char_to_byte: Vec<usize> = text
        .char_indices()
        .map(|(i, _)| i)
        .chain(std::iter::once(text.len()))
        .collect();
    let total_chars = char_to_byte.len().saturating_sub(1);
    let mut cursor = 0;

    for (idx, m) in matches.iter().enumerate() {
        let (sc, ec) = (m.start.min(total_chars), m.end.min(total_chars));
        if sc >= ec {
            continue;
        }
        let (sb, eb) = (char_to_byte[sc], char_to_byte[ec]);
        if sb < cursor || eb > text.len() {
            continue;
        }
        if sb > cursor {
            job.append(&text[cursor..sb], 0.0, normal.clone());
        }
        let bg = if selected_idx == Some(idx) {
            egui::Color32::from_rgb(255, 165, 0)
        } else {
            egui::Color32::from_rgb(255, 243, 128)
        };
        job.append(
            &text[sb..eb],
            0.0,
            TextFormat {
                font_id: font_id.clone(),
                color: egui::Color32::BLACK,
                background: bg,
                ..Default::default()
            },
        );
        cursor = eb;
    }

    if cursor < text.len() {
        job.append(&text[cursor..], 0.0, normal);
    }
    job
}

fn format_match_preview(text: &str, max_chars: usize) -> String {
    let escaped = text
        .replace('\r', "\\r")
        .replace('\n', "\\n")
        .replace('\t', "\\t");
    if escaped.chars().count() <= max_chars {
        escaped
    } else {
        let truncated: String = escaped.chars().take(max_chars.saturating_sub(1)).collect();
        format!("{truncated}…")
    }
}
