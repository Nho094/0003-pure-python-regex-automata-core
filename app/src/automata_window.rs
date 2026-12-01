use crate::bridge::AutomataResponse;
use eframe::egui;

#[derive(Clone, Copy, PartialEq, Eq)]
enum AutomataTab {
    Nfa,
    Dfa,
    MinDfa,
}

pub struct AutomataWindow {
    open: bool,
    pattern: String,
    result: Option<Result<AutomataResponse, String>>,
    active_tab: AutomataTab,
}

impl AutomataWindow {
    pub fn new() -> Self {
        Self {
            open: false,
            pattern: String::new(),
            result: None,
            active_tab: AutomataTab::MinDfa,
        }
    }

    pub fn open(&mut self, pattern: String, result: Result<AutomataResponse, String>) {
        self.pattern = pattern;
        self.result = Some(result);
        self.open = true;
    }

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
                ui.horizontal(|ui| {
                    ui.strong("Biểu thức chính quy:");
                    ui.monospace(&self.pattern);
                });
                ui.separator();

                let data = match &self.result {
                    Some(Ok(data)) => data,
                    Some(Err(err)) => {
                        ui.colored_label(egui::Color32::from_rgb(200, 40, 40), err);
                        return;
                    }
                    None => {
                        ui.label("Chưa có dữ liệu bảng Automata.");
                        return;
                    }
                };

                ui.label(format!(
                    "Số trạng thái — NFA: {} | DFA: {} | DFA tối tiểu: {}",
                    data.stats.nfa_states, data.stats.dfa_states, data.stats.min_dfa_states
                ));
                ui.add_space(6.0);

                ui.horizontal(|ui| {
                    ui.selectable_value(&mut self.active_tab, AutomataTab::Nfa, "NFA-ε");
                    ui.selectable_value(&mut self.active_tab, AutomataTab::Dfa, "DFA");
                    ui.selectable_value(&mut self.active_tab, AutomataTab::MinDfa, "DFA tối tiểu");
                });
                ui.separator();

                let table = match self.active_tab {
                    AutomataTab::Nfa => &data.nfa_table,
                    AutomataTab::Dfa => &data.dfa_table,
                    AutomataTab::MinDfa => &data.min_dfa_table,
                };
                egui::ScrollArea::both()
                    .auto_shrink([false, false])
                    .show(ui, |ui| {
                        ui.add(egui::Label::new(egui::RichText::new(table).monospace()).selectable(true));
                    });
            });
        self.open = open;
    }
}
