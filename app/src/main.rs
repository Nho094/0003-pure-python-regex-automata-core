mod automata_window;
mod bridge;
mod editor;
mod giaodien;

use bridge::PythonBridge;
use eframe::egui;
use editor::RegexEditorApp;
use std::env;
use std::process::ExitCode;

fn run_selftest() -> Result<(), String> {
    let bridge = PythonBridge::new();
    let resp = bridge.search("o+", "wood", true)?;
    if resp.count != 1 || resp.matches.len() != 1 {
        return Err(format!("search count={}, len={}", resp.count, resp.matches.len()));
    }
    let m = &resp.matches[0];
    if m.text != "oo" || m.start != 1 || m.end != 3 {
        return Err(format!("search match text='{}' {}..{}", m.text, m.start, m.end));
    }

    let stats = bridge.stats("hello world\nfoo bar baz")?;
    if (stats.lines, stats.words, stats.chars) != (2, 5, 23) {
        return Err(format!("stats=({}, {}, {})", stats.lines, stats.words, stats.chars));
    }

    let rep = bridge.replace_all("o+", "wood good", "a", true)?;
    if rep.count != 2 || rep.text != "wad gad" {
        return Err(format!("replace_all count={}, text='{}'", rep.count, rep.text));
    }
    Ok(())
}

fn main() -> ExitCode {
    if env::args().any(|arg| arg == "--selftest") {
        return match run_selftest() {
            Ok(()) => {
                println!("SELFTEST OK");
                ExitCode::SUCCESS
            }
            Err(err) => {
                eprintln!("SELFTEST FAILED: {err}");
                ExitCode::FAILURE
            }
        };
    }

    let options = eframe::NativeOptions {
        viewport: egui::ViewportBuilder::default()
            .with_inner_size([980.0, 680.0])
            .with_min_inner_size([640.0, 420.0]),
        ..Default::default()
    };
    match eframe::run_native(
        "Regex Editor — Trình soạn thảo tìm kiếm bằng Automata",
        options,
        Box::new(|cc| {
            giaodien::ap_dung_giao_dien(&cc.egui_ctx);
            Ok(Box::new(RegexEditorApp::new()))
        }),
    ) {
        Ok(()) => ExitCode::SUCCESS,
        Err(err) => {
            eprintln!("Không thể khởi chạy giao diện đồ họa: {err}");
            ExitCode::FAILURE
        }
    }
}