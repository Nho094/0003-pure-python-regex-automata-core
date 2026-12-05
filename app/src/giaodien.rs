use eframe::egui;

// Bảng màu theo VS Code Dark+
const BG_EDITOR: egui::Color32 = egui::Color32::from_rgb(0x1E, 0x1E, 0x1E);
const BG_PANEL: egui::Color32 = egui::Color32::from_rgb(0x25, 0x25, 0x26);
const BG_FAINT: egui::Color32 = egui::Color32::from_rgb(0x2A, 0x2D, 0x2E);

const BTN_INACTIVE: egui::Color32 = egui::Color32::from_rgb(0x3C, 0x3C, 0x3C);
const BTN_HOVER: egui::Color32 = egui::Color32::from_rgb(0x4A, 0x4A, 0x4A);
const BTN_ACTIVE: egui::Color32 = egui::Color32::from_rgb(0x2D, 0x2D, 0x30);

const BORDER: egui::Color32 = egui::Color32::from_rgb(0x3F, 0x3F, 0x46);
const TEXT_PRIMARY: egui::Color32 = egui::Color32::from_rgb(0xCC, 0xCC, 0xCC);
const TEXT_SECONDARY: egui::Color32 = egui::Color32::from_rgb(0x85, 0x85, 0x85);

// Xanh đặc trưng của VS Code, chỉ dùng cho viền khi tương tác
const ACCENT: egui::Color32 = egui::Color32::from_rgb(0x0E, 0x63, 0x9C);
// Màu vùng chọn trong editor của VS Code
const SELECTION_BG: egui::Color32 = egui::Color32::from_rgb(0x26, 0x4F, 0x78);

const STROKE_WIDTH: f32 = 1.0;

pub fn ap_dung_giao_dien(ctx: &egui::Context) {
    let mut visuals = egui::Visuals::dark();

    // Nền phân tầng
    visuals.panel_fill = BG_PANEL;
    visuals.window_fill = BG_PANEL;
    visuals.extreme_bg_color = BG_EDITOR;
    visuals.faint_bg_color = BG_FAINT;
    visuals.override_text_color = Some(TEXT_PRIMARY);

    // Cửa sổ phụ
    visuals.window_rounding = egui::Rounding::same(6.0);
    visuals.window_stroke = egui::Stroke::new(STROKE_WIDTH, BORDER);

    // Vùng chọn giống VS Code
    visuals.selection.bg_fill = SELECTION_BG;
    visuals.selection.stroke = egui::Stroke::new(STROKE_WIDTH, TEXT_PRIMARY);

    // Con trỏ / liên kết dùng xanh nhẹ
    visuals.hyperlink_color = egui::Color32::from_rgb(0x4F, 0xC1, 0xFF);

    let widget_rounding = egui::Rounding::same(4.0);

    visuals.widgets.noninteractive.bg_fill = BG_PANEL;
    visuals.widgets.noninteractive.bg_stroke = egui::Stroke::new(STROKE_WIDTH, BORDER);
    visuals.widgets.noninteractive.fg_stroke = egui::Stroke::new(STROKE_WIDTH, TEXT_SECONDARY);
    visuals.widgets.noninteractive.rounding = widget_rounding;

    visuals.widgets.inactive.bg_fill = BTN_INACTIVE;
    visuals.widgets.inactive.weak_bg_fill = BTN_INACTIVE;
    visuals.widgets.inactive.bg_stroke = egui::Stroke::new(STROKE_WIDTH, BORDER);
    visuals.widgets.inactive.fg_stroke = egui::Stroke::new(STROKE_WIDTH, TEXT_PRIMARY);
    visuals.widgets.inactive.rounding = widget_rounding;

    visuals.widgets.hovered.bg_fill = BTN_HOVER;
    visuals.widgets.hovered.weak_bg_fill = BTN_HOVER;
    visuals.widgets.hovered.bg_stroke = egui::Stroke::new(STROKE_WIDTH, ACCENT);
    visuals.widgets.hovered.fg_stroke = egui::Stroke::new(STROKE_WIDTH, TEXT_PRIMARY);
    visuals.widgets.hovered.rounding = widget_rounding;

    visuals.widgets.active.bg_fill = BTN_ACTIVE;
    visuals.widgets.active.weak_bg_fill = BTN_ACTIVE;
    visuals.widgets.active.bg_stroke = egui::Stroke::new(STROKE_WIDTH, ACCENT);
    visuals.widgets.active.fg_stroke = egui::Stroke::new(STROKE_WIDTH, TEXT_PRIMARY);
    visuals.widgets.active.rounding = widget_rounding;

    visuals.widgets.open.bg_fill = BTN_HOVER;
    visuals.widgets.open.weak_bg_fill = BTN_HOVER;
    visuals.widgets.open.bg_stroke = egui::Stroke::new(STROKE_WIDTH, ACCENT);
    visuals.widgets.open.fg_stroke = egui::Stroke::new(STROKE_WIDTH, TEXT_PRIMARY);
    visuals.widgets.open.rounding = widget_rounding;

    ctx.set_visuals(visuals);

    ctx.style_mut(|style| {
        style.spacing.item_spacing = egui::vec2(8.0, 6.0);
        style.spacing.button_padding = egui::vec2(10.0, 5.0);
        style.spacing.window_margin = egui::Margin::same(12.0);
    });
}