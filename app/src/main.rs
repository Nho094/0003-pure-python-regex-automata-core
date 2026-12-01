//! Diem khoi chay ung dung soan thao van ban tim kiem bang bieu thuc chinh quy.
//!
//! Ho tro che do `--selftest` khong mo cua so do hoa de kiem tra ket noi
//! giua Rust (`bridge.rs`) va loi Python (`regex_core/cli.py`).

mod automata_window;
mod bridge;
mod editor;

use bridge::PythonBridge;
use eframe::egui;
use editor::RegexEditorApp;
use std::env;
use std::process::ExitCode;

fn run_selftest() -> Result<(), String> {
    let bridge = PythonBridge::new();
    let resp = bridge.search("o+", "wood", true)?;

    if resp.count != 1 || resp.matches.len() != 1 {
        return Err(format!(
            "Kỳ vọng count == 1 và 1 kết quả khớp, nhưng nhận được count = {}, matches.len() = {}",
            resp.count,
            resp.matches.len()
        ));
    }

    let first = &resp.matches[0];
    if first.text != "oo" || first.start != 1 || first.end != 3 {
        return Err(format!(
            "Kết quả khớp không đúng kỳ vọng: text='{}', start={}, end={}",
            first.text, first.start, first.end
        ));
    }

    let stats = bridge.stats("hello world\nfoo bar baz")?;
    if stats.lines != 2 || stats.words != 5 || stats.chars != 23 {
        return Err(format!(
            "Kết quả stats không đúng kỳ vọng: lines={}, words={}, chars={}",
            stats.lines, stats.words, stats.chars
        ));
    }

    let replaced = bridge.replace_all("o+", "wood good", "a", true)?;
    if replaced.count != 2 || replaced.text != "wad gad" {
        return Err(format!(
            "Kết quả replace_all không đúng kỳ vọng: count={}, text='{}'",
            replaced.count, replaced.text
        ));
    }

    Ok(())
}

fn main() -> ExitCode {
    if env::args().any(|arg| arg == "--selftest") {
        match run_selftest() {
            Ok(()) => {
                println!("SELFTEST OK");
                return ExitCode::SUCCESS;
            }
            Err(err) => {
                eprintln!("SELFTEST FAILED: {err}");
                return ExitCode::FAILURE;
            }
        }
    }

    let native_options = eframe::NativeOptions {
        viewport: egui::ViewportBuilder::default()
            .with_inner_size([980.0, 680.0])
            .with_min_inner_size([640.0, 420.0]),
        ..Default::default()
    };

    match eframe::run_native(
        "Regex Editor — Trình soạn thảo tìm kiếm bằng Automata",
        native_options,
        Box::new(|_cc| Ok(Box::new(RegexEditorApp::new()))),
    ) {
        Ok(()) => ExitCode::SUCCESS,
        Err(err) => {
            eprintln!("Không thể khởi chạy giao diện đồ họa: {err}");
            ExitCode::FAILURE
        }
    }
}
