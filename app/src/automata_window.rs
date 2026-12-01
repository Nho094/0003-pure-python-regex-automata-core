//! Cua so phu hien thi bang chuyen trang thai NFA, DFA va DFA toi tieu.

use crate::bridge::AutomataResponse;
use eframe::egui;

/// Tab dang chon trong cua so xem bang Automata.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
enum AutomataTab {
    Nfa,
    Dfa,
    MinDfa,
}

/// Cua so hien thi bang chuyen trang thai va thong ke so trang thai.
#[derive(Debug, Clone)]
pub struct AutomataWindow {
    open: bool,
    pattern: String,
    data: Option<AutomataResponse>,
    error: Option<String>,
    active_tab: AutomataTab,
}

impl Default for AutomataWindow {
    fn default() -> Self {
        Self::new()
    }
}

impl AutomataWindow {
    /// Khoi tao cua so o trang thai dong.
    pub fn new() -> Self {
        Self {
            open: false,
            pattern: String::new(),
            data: None,
            error: None,
            active_tab: AutomataTab::MinDfa,
        }
    }

    /// Mo cua so voi du lieu bang Automata tra ve tu `bridge.rs`.
    pub fn open_with_data(&mut self, pattern: String, data: AutomataResponse) {
        self.pattern = pattern;
        self.data = Some(data);
        self.error = None;
        self.open = true;
    }

    /// Mo cua so voi thong bao loi khi khong tao duoc bang Automata.
    pub fn open_with_error(&mut self, pattern: String, error: String) {
        self.pattern = pattern;
        self.data = None;
        self.error = Some(error);
        self.open = true;
    }

    /// Kiem tra cua so co dang mo hay khong.
    pub fn is_open(&self) -> bool {
        self.open
    }

    /// Ve cua so bang Automata tren giao dien egui.
    pub fn show(&mut self, ctx: &egui::Context) {
        if !self.open {
            return;
        }

        let mut open = self.open;
        egui::Window::new("Xem bảng Automata")
            .open(&mut open)
            .default_size([760.0, 520.0])
            .resizable(true)
            .show(ctx, |ui| {
                self.render_contents(ui);
            });
        self.open = open;
    }

    fn render_contents(&mut self, ui: &mut egui::Ui) {
        ui.horizontal(|ui| {
            ui.strong("Biểu thức chính quy:");
            ui.monospace(&self.pattern);
        });
        ui.separator();

        if let Some(err) = &self.error {
            ui.colored_label(egui::Color32::from_rgb(200, 40, 40), err);
            return;
        }

        let Some(data) = &self.data else {
            ui.label("Chưa có dữ liệu bảng Automata.");
            return;
        };

        ui.horizontal_wrapped(|ui| {
            ui.label(format!(
                "Số trạng thái — NFA: {} | DFA: {} | DFA tối tiểu: {}",
                data.stats.nfa_states, data.stats.dfa_states, data.stats.min_dfa_states
            ));
        });
        ui.add_space(6.0);

        ui.horizontal(|ui| {
            ui.selectable_value(&mut self.active_tab, AutomataTab::Nfa, "NFA-ε");
            ui.selectable_value(&mut self.active_tab, AutomataTab::Dfa, "DFA");
            ui.selectable_value(&mut self.active_tab, AutomataTab::MinDfa, "DFA tối tiểu");
        });
        ui.separator();

        let table_text = match self.active_tab {
            AutomataTab::Nfa => &data.nfa_table,
            AutomataTab::Dfa => &data.dfa_table,
            AutomataTab::MinDfa => &data.min_dfa_table,
        };

        egui::ScrollArea::both()
            .auto_shrink([false, false])
            .show(ui, |ui| {
                ui.add(
                    egui::Label::new(egui::RichText::new(table_text).monospace()).selectable(true),
                );
            });
    }
}
