//! Giao dien trinh soan thao van ban tim kiem bang bieu thuc chinh quy (egui).
//!
//! Ung dung Rust khong cai dat thuat toan automata; moi thao tac tim kiem,
//! thay the va xuat bang automata deu goi loi Python thong qua `bridge.rs`.

use crate::automata_window::AutomataWindow;
use crate::bridge::{MatchResult, PythonBridge, TextStatsResponse};
use eframe::egui;
use egui::text::{LayoutJob, TextFormat};
use std::fs;
use std::path::PathBuf;
use std::process::Command;

/// Mau regex co san de nguoi dung chon nhanh.
const REGEX_PRESETS: &[(&str, &str)] = &[
    ("Email", r"[\w.-]+@[\w.-]+"),
    ("Số", r"\d+"),
    ("Ngày dd-mm-yy", r"\d\d-\d\d-\d\d"),
    ("Từ viết hoa đầu", r"[A-Z][a-z]*"),
    ("Từ dài 5 ký tự", r"\w\w\w\w\w"),
];

/// Hanh dong dang cho xac nhan khi van ban co thay doi chua luu.
#[derive(Clone, Copy, PartialEq, Eq)]
enum PendingAction {
    NewFile,
    OpenFile,
    CloseApp,
}

/// Ung dung trinh soan thao van ban ho tro tim kiem va thay the bang Regex.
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

impl Default for RegexEditorApp {
    fn default() -> Self {
        Self::new()
    }
}

impl RegexEditorApp {
    /// Khoi tao trinh soan thao voi cau hinh `PythonBridge` mac dinh.
    pub fn new() -> Self {
        Self::with_bridge(PythonBridge::new())
    }

    /// Khoi tao trinh soan thao voi mot `PythonBridge` cu the.
    pub fn with_bridge(bridge: PythonBridge) -> Self {
        Self {
            bridge,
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

    /// Cap nhat thong ke van ban (so dong, so tu, so ky tu) thong qua lenh `stats`.
    pub fn refresh_text_stats(&mut self) {
        if self.text.is_empty() {
            self.text_stats = TextStatsResponse::default();
            return;
        }
        if let Ok(stats) = self.bridge.stats(&self.text) {
            self.text_stats = stats;
        }
    }

    /// Chon mot ket qua khop theo chi so va yeu cau cuon/boi chon trong vung soan thao.
    pub fn select_match(&mut self, idx: usize) {
        if idx >= self.matches.len() {
            return;
        }
        self.current_match_idx = Some(idx);
        self.pending_focus_match = true;
        self.error_message = None;
        let m = &self.matches[idx];
        self.status_message = format!(
            "Đang chọn kết quả {}/{} (dòng {}, cột {})",
            idx + 1,
            self.matches.len(),
            m.line,
            m.col
        );
    }

    /// Thuc hien tim kiem toan bo ket qua khop trong van ban.
    pub fn run_search(&mut self) {
        if self.pattern.is_empty() {
            self.matches.clear();
            self.current_match_idx = None;
            self.pending_focus_match = false;
            self.error_message = Some("Vui lòng nhập biểu thức chính quy.".to_string());
            return;
        }

        match self.bridge.search(&self.pattern, &self.text, self.minimize) {
            Ok(resp) => {
                self.matches = resp.matches;
                if self.matches.is_empty() {
                    self.current_match_idx = None;
                    self.pending_focus_match = false;
                } else {
                    self.current_match_idx = Some(0);
                    self.pending_focus_match = true;
                }
                self.error_message = None;
                self.status_message = format!("Tìm thấy {} kết quả", resp.count);
            }
            Err(err) => {
                self.matches.clear();
                self.current_match_idx = None;
                self.pending_focus_match = false;
                self.error_message = Some(err);
            }
        }
    }

    /// Chuyen sang ket qua khop tiep theo (quay vong ve dau neu het).
    pub fn find_next(&mut self) {
        if self.matches.is_empty() {
            if !self.pattern.is_empty() {
                self.run_search();
            } else {
                self.error_message = Some("Vui lòng nhập biểu thức chính quy.".to_string());
            }
            return;
        }

        let next_idx = match self.current_match_idx {
            Some(idx) => (idx + 1) % self.matches.len(),
            None => 0,
        };
        self.select_match(next_idx);
    }

    /// Thay the ket qua khop dang duoc chon.
    pub fn replace_current(&mut self) {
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
            Err(err) => {
                self.error_message = Some(err);
            }
        }
    }

    /// Thay the toan bo cac ket qua khop trong van ban.
    pub fn replace_all(&mut self) {
        if self.pattern.is_empty() {
            self.error_message = Some("Vui lòng nhập biểu thức chính quy.".to_string());
            return;
        }

        match self.bridge.replace_all(
            &self.pattern,
            &self.text,
            &self.replacement,
            self.minimize,
        ) {
            Ok(resp) => {
                if resp.text != self.text {
                    self.is_dirty = true;
                }
                self.text = resp.text;
                self.refresh_text_stats();
                self.matches.clear();
                self.current_match_idx = None;
                self.error_message = None;
                self.status_message = format!("Đã thay thế tất cả ({} kết quả)", resp.count);
            }
            Err(err) => {
                self.error_message = Some(err);
            }
        }
    }

    /// Goi `bridge.automata` va mo cua so xem bang NFA, DFA, DFA toi tieu.
    pub fn open_automata_window(&mut self) {
        if self.pattern.is_empty() {
            self.error_message = Some("Vui lòng nhập biểu thức chính quy.".to_string());
            return;
        }

        match self.bridge.automata(&self.pattern) {
            Ok(resp) => {
                self.error_message = None;
                self.automata_window
                    .open_with_data(self.pattern.clone(), resp);
            }
            Err(err) => {
                self.error_message = Some(err.clone());
                self.automata_window
                    .open_with_error(self.pattern.clone(), err);
            }
        }
    }

    /// Yeu cau tao tep moi (hien canh bao neu co thay doi chua luu).
    pub fn request_new_file(&mut self) {
        if self.is_dirty {
            self.pending_action = Some(PendingAction::NewFile);
        } else {
            self.new_file_immediate();
        }
    }

    /// Tao tep moi ngay lap tuc va xoa trang thai hien tai.
    fn new_file_immediate(&mut self) {
        self.text.clear();
        self.text_stats = TextStatsResponse::default();
        self.matches.clear();
        self.current_match_idx = None;
        self.pending_focus_match = false;
        self.current_file = None;
        self.is_dirty = false;
        self.error_message = None;
        self.status_message = "Đã tạo tệp mới".to_string();
    }

    /// Yeu cau mo tep `.txt` (hien canh bao neu co thay doi chua luu).
    pub fn request_open_file(&mut self) {
        if self.is_dirty {
            self.pending_action = Some(PendingAction::OpenFile);
        } else {
            self.open_file();
        }
    }

    /// Mo tep `.txt` ma hoa UTF-8 thong qua hop thoai `rfd`.
    pub fn open_file(&mut self) {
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
                self.matches.clear();
                self.current_match_idx = None;
                self.pending_focus_match = false;
                self.is_dirty = false;
                self.error_message = None;
                self.status_message = format!("Đã mở tệp: {}", path.display());
                self.current_file = Some(path);
            }
            Err(err) => {
                self.error_message = Some(format!("Không thể mở tệp UTF-8: {err}"));
            }
        }
    }

    /// Luu van ban vao tep hien tai (neu da co duong dan) hoac mo hop thoai Luu thanh.
    /// Tra ve `true` neu luu thanh cong.
    pub fn save_file(&mut self) -> bool {
        if let Some(path) = self.current_file.clone() {
            match fs::write(&path, &self.text) {
                Ok(()) => {
                    self.is_dirty = false;
                    self.error_message = None;
                    self.status_message = format!("Đã lưu tệp: {}", path.display());
                    true
                }
                Err(err) => {
                    self.error_message = Some(format!("Không thể lưu tệp: {err}"));
                    false
                }
            }
        } else {
            self.save_file_as()
        }
    }

    /// Luu van ban hien tai ra tep `.txt` moi thong qua hop thoai `rfd` (Save As).
    /// Tra ve `true` neu luu thanh cong.
    pub fn save_file_as(&mut self) -> bool {
        let mut dialog = rfd::FileDialog::new().add_filter("Tệp văn bản (*.txt)", &["txt"]);
        if let Some(existing) = &self.current_file {
            if let Some(name) = existing.file_name().and_then(|n| n.to_str()) {
                dialog = dialog.set_file_name(name);
            }
        } else {
            dialog = dialog.set_file_name("van_ban.txt");
        }

        let Some(path) = dialog.save_file() else {
            return false;
        };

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

    /// Xu ly cac phim tat toan cuc: Ctrl+O, Ctrl+S, Ctrl+F, F3.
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
            self.request_open_file();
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

    /// Hien thi hop thoai xac nhan khi van ban co thay doi chua luu.
    fn render_unsaved_dialog(&mut self, ctx: &egui::Context) {
        let Some(action) = self.pending_action else {
            return;
        };

        let action_desc = match action {
            PendingAction::NewFile => "tạo tệp mới",
            PendingAction::OpenFile => "mở tệp khác",
            PendingAction::CloseApp => "đóng ứng dụng",
        };

        let mut choice: Option<&str> = None;

        egui::Window::new("Cảnh báo chưa lưu")
            .collapsible(false)
            .resizable(false)
            .anchor(egui::Align2::CENTER_CENTER, [0.0, 0.0])
            .show(ctx, |ui| {
                ui.label(format!(
                    "Văn bản hiện tại có thay đổi chưa được lưu. Bạn có muốn lưu trước khi {action_desc} không?"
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

        match choice {
            Some("save") => {
                if self.save_file() {
                    self.pending_action = None;
                    self.execute_pending_action(action, ctx);
                }
            }
            Some("discard") => {
                self.pending_action = None;
                self.execute_pending_action(action, ctx);
            }
            Some("cancel") => {
                self.pending_action = None;
            }
            _ => {}
        }
    }

    fn execute_pending_action(&mut self, action: PendingAction, ctx: &egui::Context) {
        match action {
            PendingAction::NewFile => self.new_file_immediate(),
            PendingAction::OpenFile => self.open_file(),
            PendingAction::CloseApp => {
                self.allow_close = true;
                ctx.send_viewport_cmd(egui::ViewportCommand::Close);
            }
        }
    }

    fn render_top_controls(&mut self, ui: &mut egui::Ui) {
        ui.horizontal_wrapped(|ui| {
            if ui.button("Tệp mới").clicked() {
                self.request_new_file();
            }
            if ui.button("Mở tệp (.txt)").on_hover_text("Ctrl+O").clicked() {
                self.request_open_file();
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

            let mut selected_preset: Option<(&str, &str)> = None;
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
                    self.matches.clear();
                    self.current_match_idx = None;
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
            let default_color = ui.visuals().text_color();
            let job = build_highlight_job(
                string,
                &matches,
                selected_idx,
                font_id,
                default_color,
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
                    self.matches.clear();
                    self.current_match_idx = None;
                    self.pending_focus_match = false;
                    self.refresh_text_stats();
                } else if self.pending_focus_match {
                    self.pending_focus_match = false;
                    if let Some(m) = self.current_match_idx.and_then(|i| self.matches.get(i)) {
                        let start_ccursor = egui::text::CCursor::new(m.start);
                        let end_ccursor = egui::text::CCursor::new(m.end);
                        let range = egui::text::CCursorRange::two(start_ccursor, end_ccursor);
                        output.state.cursor.set_char_range(Some(range));
                        output.state.store(ui.ctx(), output.response.id);
                        output.response.request_focus();

                        let start_cursor = output.galley.from_ccursor(start_ccursor);
                        let end_cursor = output.galley.from_ccursor(end_ccursor);
                        let start_rect = output.galley.pos_from_cursor(&start_cursor);
                        let end_rect = output.galley.pos_from_cursor(&end_cursor);
                        let target_rect = start_rect
                            .union(end_rect)
                            .translate(output.galley_pos.to_vec2())
                            .expand(24.0);
                        ui.scroll_to_rect(target_rect, Some(egui::Align::Center));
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

        let mut clicked_idx: Option<usize> = None;

        egui::ScrollArea::vertical()
            .id_salt("results_list_scroll")
            .auto_shrink([false, false])
            .show(ui, |ui| {
                egui::Grid::new("results_table_grid")
                    .num_columns(4)
                    .striped(true)
                    .spacing([8.0, 4.0])
                    .show(ui, |ui| {
                        ui.strong("#");
                        ui.strong("Dòng");
                        ui.strong("Cột");
                        ui.strong("Nội dung khớp");
                        ui.end_row();

                        for (idx, m) in self.matches.iter().enumerate() {
                            let is_selected = self.current_match_idx == Some(idx);
                            let preview = format_match_preview(&m.text, 40);

                            let idx_resp =
                                ui.selectable_label(is_selected, format!("{}", idx + 1));
                            let line_resp =
                                ui.selectable_label(is_selected, format!("{}", m.line));
                            let col_resp =
                                ui.selectable_label(is_selected, format!("{}", m.col));
                            let text_resp = ui.selectable_label(
                                is_selected,
                                egui::RichText::new(preview).monospace(),
                            );

                            if idx_resp.clicked()
                                || line_resp.clicked()
                                || col_resp.clicked()
                                || text_resp.clicked()
                            {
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
            .and_then(|idx| self.matches.get(idx))
            .map(|m| (m.line, m.col))
            .unwrap_or((1, 1));

        ui.horizontal_wrapped(|ui| {
            let file_label = self
                .current_file
                .as_ref()
                .and_then(|p| p.file_name())
                .and_then(|n| n.to_str())
                .unwrap_or("Chưa đặt tên");
            if self.is_dirty {
                ui.colored_label(
                    egui::Color32::from_rgb(200, 120, 0),
                    format!("{file_label} (chưa lưu)"),
                );
            } else {
                ui.label(file_label);
            }
            ui.separator();
            ui.label(format!(
                "{} kết quả, dòng {} cột {}",
                self.matches.len(),
                line,
                col
            ));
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
    let output = Command::new("fc-match")
        .args(["-f", "%{file}", fc_query])
        .output()
        .ok()?;
    if !output.status.success() {
        return None;
    }
    let path = PathBuf::from(String::from_utf8_lossy(&output.stdout).trim());
    fs::read(path).ok()
}

pub fn configure_vietnamese_fonts(ctx: &egui::Context) {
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

    let mut has_sans = false;
    if let Some(bytes) = find_font_bytes(&sans_candidates, "sans-serif:lang=vi:charset=1ec7") {
        fonts
            .font_data
            .insert("vn_sans".to_owned(), egui::FontData::from_owned(bytes));
        if let Some(family) = fonts.families.get_mut(&egui::FontFamily::Proportional) {
            family.insert(0, "vn_sans".to_owned());
        }
        has_sans = true;
    }

    if let Some(bytes) = find_font_bytes(&mono_candidates, "monospace:lang=vi:charset=1ec7") {
        fonts
            .font_data
            .insert("vn_mono".to_owned(), egui::FontData::from_owned(bytes));
        if let Some(family) = fonts.families.get_mut(&egui::FontFamily::Monospace) {
            family.insert(0, "vn_mono".to_owned());
        }
    }

    if has_sans {
        if let Some(family) = fonts.families.get_mut(&egui::FontFamily::Monospace) {
            family.push("vn_sans".to_owned());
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
            .show(ctx, |ui| {
                self.render_results_panel(ui);
            });

        egui::CentralPanel::default().show(ctx, |ui| {
            self.render_editor(ui);
        });

        self.automata_window.show(ctx);
        self.render_unsaved_dialog(ctx);
    }
}

/// Tao `LayoutJob` to nen vang cac doan khop va to nen cam doan dang chon.
/// Chi so `start`/`end` trong `MatchResult` la chi so ky tu Unicode, duoc quy
/// doi sang chi so byte bang `chars()` / `char_indices()` de cat chuoi an toan.
pub fn build_highlight_job(
    text: &str,
    matches: &[MatchResult],
    selected_idx: Option<usize>,
    font_id: egui::FontId,
    default_color: egui::Color32,
    wrap_width: f32,
) -> LayoutJob {
    let mut job = LayoutJob::default();
    job.wrap.max_width = wrap_width;

    let normal_format = TextFormat {
        font_id: font_id.clone(),
        color: default_color,
        ..Default::default()
    };

    if matches.is_empty() {
        job.append(text, 0.0, normal_format);
        return job;
    }

    let char_to_byte = build_char_byte_map(text);
    let total_chars = char_to_byte.len().saturating_sub(1);
    let mut cursor_byte = 0;

    for (idx, m) in matches.iter().enumerate() {
        let start_char = m.start.min(total_chars);
        let end_char = m.end.min(total_chars);
        if start_char >= end_char {
            continue;
        }

        let start_byte = char_to_byte[start_char];
        let end_byte = char_to_byte[end_char];
        if start_byte < cursor_byte || end_byte > text.len() {
            continue;
        }

        if start_byte > cursor_byte {
            job.append(&text[cursor_byte..start_byte], 0.0, normal_format.clone());
        }

        let bg = if selected_idx == Some(idx) {
            egui::Color32::from_rgb(255, 165, 0)
        } else {
            egui::Color32::from_rgb(255, 243, 128)
        };

        let highlight_format = TextFormat {
            font_id: font_id.clone(),
            color: egui::Color32::BLACK,
            background: bg,
            ..Default::default()
        };
        job.append(&text[start_byte..end_byte], 0.0, highlight_format);
        cursor_byte = end_byte;
    }

    if cursor_byte < text.len() {
        job.append(&text[cursor_byte..], 0.0, normal_format);
    }

    job
}

/// Lap bang anh xa tu chi so ky tu Unicode sang chi so byte trong chuoi UTF-8.
fn build_char_byte_map(text: &str) -> Vec<usize> {
    let mut map: Vec<usize> = Vec::with_capacity(text.chars().count() + 1);
    let mut byte_offset = 0;
    for ch in text.chars() {
        map.push(byte_offset);
        byte_offset += ch.len_utf8();
    }
    map.push(byte_offset);
    map
}

/// Dinh dang chuoi xem truoc cho noi dung khop trong bang ket qua (thay xuong dong, cat gon).
fn format_match_preview(text: &str, max_chars: usize) -> String {
    let escaped = text
        .replace('\r', "\\r")
        .replace('\n', "\\n")
        .replace('\t', "\\t");
    let count = escaped.chars().count();
    if count <= max_chars {
        escaped
    } else {
        let truncated: String = escaped.chars().take(max_chars.saturating_sub(1)).collect();
        format!("{truncated}…")
    }
}
