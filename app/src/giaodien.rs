use eframe::egui;

// Bảng màu sáng, tối ưu cho in ấn (tiết kiệm mực, tương phản cao)
const BG_EDITOR: egui::Color32 = egui::Color32::from_rgb(0xFF, 0xFF, 0xFF);
const BG_PANEL: egui::Color32 = egui::Color32::from_rgb(0xFA, 0xFA, 0xFA);
const BG_FAINT: egui::Color32 = egui::Color32::from_rgb(0xF0, 0xF0, 0xF0);

const BTN_INACTIVE: egui::Color32 = egui::Color32::from_rgb(0xF2, 0xF2, 0xF2);
const BTN_HOVER: egui::Color32 = egui::Color32::from_rgb(0xE0, 0xE0, 0xE0);
const BTN_ACTIVE: egui::Color32 = egui::Color32::from_rgb(0xCC, 0xCC, 0xCC);

// Viền xám đậm để khi in vẫn thấy rõ ranh giới các phần
const BORDER: egui::Color32 = egui::Color32::from_rgb(0x80, 0x80, 0x80);
const BORDER_STRONG: egui::Color32 = egui::Color32::from_rgb(0x40, 0x40, 0x40);
const TEXT_PRIMARY: egui::Color32 = egui::Color32::from_rgb(0x00, 0x00, 0x00);
const TEXT_SECONDARY: egui::Color32 = egui::Color32::from_rgb(0x40, 0x40, 0x40);

// Xanh đậm cho viền khi tương tác (in đen trắng vẫn ra xám đậm)
const ACCENT: egui::Color32 = egui::Color32::from_rgb(0x00, 0x4A, 0x99);
// Vùng chọn nhạt để không làm chìm chữ khi in
const SELECTION_BG: egui::Color32 = egui::Color32::from_rgb(0xB3, 0xD7, 0xFF);

const STROKE_WIDTH: f32 = 1.0;
const STROKE_WIDTH_STRONG: f32 = 1.5;

pub fn ap_dung_giao_dien(ctx: &egui::Context) {
    let mut visuals = egui::Visuals::light();

    // Nền phân tầng
    visuals.panel_fill = BG_PANEL;
    visuals.window_fill = BG_EDITOR;
    visuals.extreme_bg_color = BG_EDITOR;
    visuals.faint_bg_color = BG_FAINT;
    visuals.override_text_color = Some(TEXT_PRIMARY);

    // Cửa sổ phụ
    visuals.window_rounding = egui::Rounding::same(6.0);
    visuals.window_stroke = egui::Stroke::new(STROKE_WIDTH_STRONG, BORDER_STRONG);

    // Vùng chọn
    visuals.selection.bg_fill = SELECTION_BG;
    visuals.selection.stroke = egui::Stroke::new(STROKE_WIDTH_STRONG, ACCENT);

    // Liên kết
    visuals.hyperlink_color = egui::Color32::from_rgb(0x00, 0x3D, 0x99);

    let widget_rounding = egui::Rounding::same(4.0);

    visuals.widgets.noninteractive.bg_fill = BG_PANEL;
    visuals.widgets.noninteractive.bg_stroke = egui::Stroke::new(STROKE_WIDTH, BORDER);
    visuals.widgets.noninteractive.fg_stroke = egui::Stroke::new(STROKE_WIDTH, TEXT_SECONDARY);
    visuals.widgets.noninteractive.rounding = widget_rounding;

    visuals.widgets.inactive.bg_fill = BTN_INACTIVE;
    visuals.widgets.inactive.weak_bg_fill = BTN_INACTIVE;
    visuals.widgets.inactive.bg_stroke = egui::Stroke::new(STROKE_WIDTH_STRONG, BORDER);
    visuals.widgets.inactive.fg_stroke = egui::Stroke::new(STROKE_WIDTH, TEXT_PRIMARY);
    visuals.widgets.inactive.rounding = widget_rounding;

    visuals.widgets.hovered.bg_fill = BTN_HOVER;
    visuals.widgets.hovered.weak_bg_fill = BTN_HOVER;
    visuals.widgets.hovered.bg_stroke = egui::Stroke::new(STROKE_WIDTH_STRONG, ACCENT);
    visuals.widgets.hovered.fg_stroke = egui::Stroke::new(STROKE_WIDTH, TEXT_PRIMARY);
    visuals.widgets.hovered.rounding = widget_rounding;

    visuals.widgets.active.bg_fill = BTN_ACTIVE;
    visuals.widgets.active.weak_bg_fill = BTN_ACTIVE;
    visuals.widgets.active.bg_stroke = egui::Stroke::new(STROKE_WIDTH_STRONG, BORDER_STRONG);
    visuals.widgets.active.fg_stroke = egui::Stroke::new(STROKE_WIDTH, TEXT_PRIMARY);
    visuals.widgets.active.rounding = widget_rounding;

    visuals.widgets.open.bg_fill = BTN_HOVER;
    visuals.widgets.open.weak_bg_fill = BTN_HOVER;
    visuals.widgets.open.bg_stroke = egui::Stroke::new(STROKE_WIDTH_STRONG, ACCENT);
    visuals.widgets.open.fg_stroke = egui::Stroke::new(STROKE_WIDTH, TEXT_PRIMARY);
    visuals.widgets.open.rounding = widget_rounding;

    ctx.set_visuals(visuals);

    ctx.style_mut(|style| {
        style.spacing.item_spacing = egui::vec2(8.0, 6.0);
        style.spacing.button_padding = egui::vec2(10.0, 5.0);
        style.spacing.window_margin = egui::Margin::same(12.0);
    });
}