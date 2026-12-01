//! Giao dien trinh soan thao van ban tim kiem bang bieu thuc chinh quy (egui).
//!
//! Ung dung Rust khong cai dat thuat toan automata; moi thao tac tim kiem,
//! thay the va xuat bang automata deu goi loi Python thong qua `bridge.rs`.

use crate::automata_window::AutomataWindow;
use crate::bridge::{MatchResult, PythonBridge};
use eframe::egui;
use egui::text::{LayoutJob, TextFormat};
use std::fs;
use std::path::PathBuf;

/// Ung dung trinh soan thao van ban ho tro tim kiem va thay the bang Regex.
pub struct RegexEditorApp {
    bridge: PythonBridge,
    text: String,
    pattern: String,
    replacement: String,
    minimize: bool,
    matches: Vec<MatchResult>,
    current_match_idx: Option<usize>,
    current_file: Option<PathBuf>,
    status_message: String,
    error_message: Option<String>,
    automata_window: AutomataWindow,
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
            current_file: None,
            status_message: "Sẵn sàng".to_string(),
            error_message: None,
            automata_window: AutomataWindow::new(),
        }
    }

    /// Thuc hien tim kiem toan bo ket qua khop trong van ban.
    pub fn run_search(&mut self) {
        if self.pattern.is_empty() {
            self.matches.clear();
            self.current_match_idx = None;
            self.error_message = Some("Vui lòng nhập biểu thức chính quy.".to_string());
            return;
        }

        match self.bridge.search(&self.pattern, &self.text, self.minimize) {
            Ok(resp) => {
                self.matches = resp.matches;
                self.current_match_idx = if self.matches.is_empty() {
                    None
                } else {
                    Some(0)
                };
                self.error_message = None;
                self.status_message = format!("Tìm thấy {} kết quả", resp.count);
            }
            Err(err) => {
                self.matches.clear();
                self.current_match_idx = None;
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
        self.current_match_idx = Some(next_idx);
        self.error_message = None;
        self.status_message = format!("Đang chọn kết quả {}/{}", next_idx + 1, self.matches.len());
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
                self.text = resp.text;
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
                self.text = resp.text;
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
                self.matches.clear();
                self.current_match_idx = None;
                self.error_message = None;
                self.status_message = format!("Đã mở tệp: {}", path.display());
                self.current_file = Some(path);
            }
            Err(err) => {
                self.error_message = Some(format!("Không thể mở tệp UTF-8: {err}"));
            }
        }
    }

    /// Luu van ban hien tai ra tep `.txt` ma hoa UTF-8 thong qua hop thoai `rfd`.
    pub fn save_file(&mut self) {
        let mut dialog = rfd::FileDialog::new().add_filter("Tệp văn bản (*.txt)", &["txt"]);
        if let Some(existing) = &self.current_file {
            if let Some(name) = existing.file_name().and_then(|n| n.to_str()) {
                dialog = dialog.set_file_name(name);
            }
        } else {
            dialog = dialog.set_file_name("van_ban.txt");
        }

        let Some(path) = dialog.save_file() else {
            return;
        };

        match fs::write(&path, &self.text) {
            Ok(()) => {
                self.error_message = None;
                self.status_message = format!("Đã lưu tệp: {}", path.display());
                self.current_file = Some(path);
            }
            Err(err) => {
                self.error_message = Some(format!("Không thể lưu tệp: {err}"));
            }
        }
    }

    fn render_top_controls(&mut self, ui: &mut egui::Ui) {
        ui.horizontal(|ui| {
            if ui.button("Mở tệp (.txt)").clicked() {
                self.open_file();
            }
            if ui.button("Lưu tệp (.txt)").clicked() {
                self.save_file();
            }
            ui.separator();
            if ui.button("Xem bảng Automata").clicked() {
                self.open_automata_window();
            }
            ui.checkbox(&mut self.minimize, "Tối tiểu hóa DFA");
        });

        ui.add_space(4.0);

        ui.horizontal(|ui| {
            ui.label("Regex:");
            let regex_resp = ui.add(
                egui::TextEdit::singleline(&mut self.pattern)
                    .hint_text("Ví dụ: (a|b)*abb hoặc \\d+")
                    .desired_width(260.0),
            );
            if regex_resp.lost_focus() && ui.input(|i| i.key_pressed(egui::Key::Enter)) {
                self.run_search();
            }

            if ui.button("Tìm").clicked() {
                self.run_search();
            }
            if ui.button("Find Next").clicked() {
                self.find_next();
            }
        });

        ui.add_space(4.0);

        ui.horizontal(|ui| {
            ui.label("Thay thế:");
            ui.add(
                egui::TextEdit::singleline(&mut self.replacement)
                    .hint_text("Chuỗi thay thế (văn bản thuần)")
                    .desired_width(260.0),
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
            .auto_shrink([false, false])
            .show(ui, |ui| {
                let response = ui.add_sized(
                    ui.available_size(),
                    egui::TextEdit::multiline(&mut self.text)
                        .font(egui::TextStyle::Monospace)
                        .layouter(&mut layouter),
                );
                if response.changed() {
                    self.matches.clear();
                    self.current_match_idx = None;
                }
            });
    }

    fn render_status_bar(&self, ui: &mut egui::Ui) {
        let (line, col) = self
            .current_match_idx
            .and_then(|idx| self.matches.get(idx))
            .map(|m| (m.line, m.col))
            .unwrap_or((1, 1));

        ui.horizontal_wrapped(|ui| {
            ui.label(format!(
                "{} kết quả, dòng {} cột {}",
                self.matches.len(),
                line,
                col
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

impl eframe::App for RegexEditorApp {
    fn update(&mut self, ctx: &egui::Context, _frame: &mut eframe::Frame) {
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

        egui::CentralPanel::default().show(ctx, |ui| {
            self.render_editor(ui);
        });

        self.automata_window.show(ctx);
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
