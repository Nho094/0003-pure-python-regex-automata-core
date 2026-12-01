//! Cau noi JSON giua ung dung Rust va loi Python `regex_core/cli.py`.
//!
//! Moi thao tac regex (tim kiem, thay the, xuat bang automata) duoc gui qua
//! stdin/stdout duoi dang JSON UTF-8. Moi loi tien trinh hoac loi JSON deu tra
//! ve `Result<T, String>` de hien thi tren thanh trang thai ma khong panic.

use serde::{Deserialize, Serialize};
use serde_json::Value;
use std::env;
use std::io::{ErrorKind, Write};
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};

/// Kieu ket qua chung cho cac thao tac goi cau noi Python.
pub type BridgeResult<T> = Result<T, String>;

/// Mot ket qua khop trong van ban (chi so tinh theo ky tu Unicode).
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct MatchResult {
    pub start: usize,
    pub end: usize,
    pub text: String,
    pub line: usize,
    pub col: usize,
}

/// Ket qua tra ve cua lenh `search`.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct SearchResponse {
    pub count: usize,
    pub matches: Vec<MatchResult>,
}

/// Ket qua tra ve cua lenh `replace_one` va `replace_all`.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct ReplaceResponse {
    pub text: String,
    pub count: usize,
}

/// Thong ke so trang thai cua NFA, DFA va DFA toi tieu.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub struct AutomataStats {
    pub nfa_states: usize,
    pub dfa_states: usize,
    pub min_dfa_states: usize,
}

/// Ket qua tra ve cua lenh `automata`.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct AutomataResponse {
    pub nfa_table: String,
    pub dfa_table: String,
    pub min_dfa_table: String,
    pub stats: AutomataStats,
}

/// Ket qua tra ve cua lenh `stats` (thong ke van ban).
#[derive(Debug, Clone, Copy, Default, PartialEq, Eq, Serialize, Deserialize)]
pub struct TextStatsResponse {
    pub lines: usize,
    pub words: usize,
    pub chars: usize,
}

/// Goi tin yeu cau gui toi `regex_core/cli.py`.
#[derive(Debug, Clone, Serialize)]
struct CliRequest<'a> {
    cmd: &'a str,
    pattern: &'a str,
    #[serde(skip_serializing_if = "Option::is_none")]
    text: Option<&'a str>,
    #[serde(skip_serializing_if = "Option::is_none")]
    replacement: Option<&'a str>,
    #[serde(skip_serializing_if = "Option::is_none")]
    index: Option<usize>,
    minimize: bool,
}

/// Cau noi goi tien trinh Python `regex_core/cli.py`.
#[derive(Debug, Clone)]
pub struct PythonBridge {
    core_dir: PathBuf,
    python_override: Option<String>,
}

impl Default for PythonBridge {
    fn default() -> Self {
        Self::new()
    }
}

impl PythonBridge {
    /// Khoi tao cau noi tu bien moi truong `REGEX_CORE_DIR` va `REGEX_PYTHON`.
    pub fn new() -> Self {
        let python_override = env::var("REGEX_PYTHON")
            .ok()
            .map(|v| v.trim().to_string())
            .filter(|v| !v.is_empty());
        Self {
            core_dir: resolve_core_dir(),
            python_override,
        }
    }

    /// Khoi tao cau noi voi thu muc goc va lenh Python tuy chinh.
    pub fn with_config(core_dir: PathBuf, python_override: Option<String>) -> Self {
        Self {
            core_dir,
            python_override,
        }
    }

    /// Tra ve thu muc goc chua `regex_core/cli.py`.
    pub fn core_dir(&self) -> &Path {
        &self.core_dir
    }

    /// Tim tat ca ket qua khop cua `pattern` trong `text`.
    pub fn search(&self, pattern: &str, text: &str, minimize: bool) -> BridgeResult<SearchResponse> {
        let req = CliRequest {
            cmd: "search",
            pattern,
            text: Some(text),
            replacement: None,
            index: None,
            minimize,
        };
        let value = self.send_request(&req)?;
        serde_json::from_value(value)
            .map_err(|err| format!("Lỗi đọc kết quả tìm kiếm từ JSON: {err}"))
    }

    /// Thay the ket qua khop thu `index` (dem tu 0).
    pub fn replace_one(
        &self,
        pattern: &str,
        text: &str,
        replacement: &str,
        index: usize,
        minimize: bool,
    ) -> BridgeResult<ReplaceResponse> {
        let req = CliRequest {
            cmd: "replace_one",
            pattern,
            text: Some(text),
            replacement: Some(replacement),
            index: Some(index),
            minimize,
        };
        let value = self.send_request(&req)?;
        serde_json::from_value(value)
            .map_err(|err| format!("Lỗi đọc kết quả thay thế từ JSON: {err}"))
    }

    /// Thay the toan bo ket qua khop trong `text`.
    pub fn replace_all(
        &self,
        pattern: &str,
        text: &str,
        replacement: &str,
        minimize: bool,
    ) -> BridgeResult<ReplaceResponse> {
        let req = CliRequest {
            cmd: "replace_all",
            pattern,
            text: Some(text),
            replacement: Some(replacement),
            index: None,
            minimize,
        };
        let value = self.send_request(&req)?;
        serde_json::from_value(value)
            .map_err(|err| format!("Lỗi đọc kết quả thay thế tất cả từ JSON: {err}"))
    }

    /// Xuat bang chuyen NFA, DFA, DFA toi tieu va thong ke so trang thai.
    pub fn automata(&self, pattern: &str) -> BridgeResult<AutomataResponse> {
        let req = CliRequest {
            cmd: "automata",
            pattern,
            text: None,
            replacement: None,
            index: None,
            minimize: true,
        };
        let value = self.send_request(&req)?;
        serde_json::from_value(value)
            .map_err(|err| format!("Lỗi đọc bảng Automata từ JSON: {err}"))
    }

    /// Lay thong ke so dong, so tu va so ky tu cua van ban tu `cli.py`.
    pub fn stats(&self, text: &str) -> BridgeResult<TextStatsResponse> {
        let req = CliRequest {
            cmd: "stats",
            pattern: "",
            text: Some(text),
            replacement: None,
            index: None,
            minimize: true,
        };
        let value = self.send_request(&req)?;
        serde_json::from_value(value)
            .map_err(|err| format!("Lỗi đọc thống kê văn bản từ JSON: {err}"))
    }

    /// Gui mot yeu cau JSON toi `regex_core/cli.py` va kiem tra truong `ok`.
    fn send_request(&self, req: &CliRequest<'_>) -> BridgeResult<Value> {
        let payload = serde_json::to_string(req)
            .map_err(|err| format!("Lỗi tạo JSON yêu cầu: {err}"))?;
        let cli_path = self.core_dir.join("regex_core").join("cli.py");
        if !cli_path.is_file() {
            return Err(format!(
                "Không tìm thấy tệp cli.py tại: {}",
                cli_path.display()
            ));
        }

        let stdout = self.invoke_python(&cli_path, &payload)?;
        let value: Value = serde_json::from_str(stdout.trim())
            .map_err(|err| format!("Phản hồi JSON từ cli.py không hợp lệ: {err}"))?;

        let ok = value.get("ok").and_then(Value::as_bool).unwrap_or(false);
        if !ok {
            let msg = value
                .get("error")
                .and_then(Value::as_str)
                .unwrap_or("Lỗi không xác định từ regex_core");
            return Err(msg.to_string());
        }
        Ok(value)
    }

    /// Chay tien trinh Python theo thu tu: `REGEX_PYTHON`, `python3`, `python`.
    fn invoke_python(&self, cli_path: &Path, payload: &str) -> BridgeResult<String> {
        let candidates = self.python_candidates();
        let mut last_not_found = false;

        for python_cmd in &candidates {
            let spawn_result = Command::new(python_cmd)
                .arg(cli_path)
                .current_dir(&self.core_dir)
                .stdin(Stdio::piped())
                .stdout(Stdio::piped())
                .stderr(Stdio::piped())
                .spawn();

            let mut child = match spawn_result {
                Ok(child) => child,
                Err(err) if err.kind() == ErrorKind::NotFound => {
                    last_not_found = true;
                    continue;
                }
                Err(err) => {
                    return Err(format!(
                        "Không thể khởi chạy trình thông dịch '{python_cmd}': {err}"
                    ));
                }
            };

            if let Some(mut stdin) = child.stdin.take() {
                if let Err(err) = stdin.write_all(payload.as_bytes()) {
                    let _ = child.kill();
                    return Err(format!("Lỗi ghi dữ liệu vào stdin của cli.py: {err}"));
                }
            } else {
                let _ = child.kill();
                return Err("Không thể mở stdin của tiến trình Python".to_string());
            }

            let output = child
                .wait_with_output()
                .map_err(|err| format!("Lỗi chờ tiến trình Python kết thúc: {err}"))?;

            if !output.status.success() {
                let stderr = String::from_utf8_lossy(&output.stderr).trim().to_string();
                let detail = if stderr.is_empty() {
                    format!("mã thoát {:?}", output.status.code())
                } else {
                    stderr
                };
                return Err(format!("Tiến trình Python thất bại: {detail}"));
            }

            let stdout = String::from_utf8(output.stdout)
                .map_err(|err| format!("Đầu ra của cli.py không phải UTF-8 hợp lệ: {err}"))?;
            return Ok(stdout);
        }

        if last_not_found {
            Err(format!(
                "Không tìm thấy trình thông dịch Python (đã thử: {}). Hãy đặt biến môi trường REGEX_PYTHON.",
                candidates.join(", ")
            ))
        } else {
            Err("Không có trình thông dịch Python khả dụng".to_string())
        }
    }

    /// Danh sach ung vien lenh Python theo thu tu uu tien.
    fn python_candidates(&self) -> Vec<String> {
        let mut list = Vec::new();
        if let Some(custom) = &self.python_override {
            list.push(custom.clone());
        }
        for fallback in ["python3", "python"] {
            if !list.iter().any(|item| item == fallback) {
                list.push(fallback.to_string());
            }
        }
        list
    }
}

/// Tim thu muc goc chua `regex_core/cli.py`.
/// Uu tien `REGEX_CORE_DIR`, sau do thu muc hien tai, thu muc cha cua `app/`.
pub fn resolve_core_dir() -> PathBuf {
    if let Ok(dir) = env::var("REGEX_CORE_DIR") {
        let trimmed = dir.trim();
        if !trimmed.is_empty() {
            return PathBuf::from(trimmed);
        }
    }

    if let Ok(cwd) = env::current_dir() {
        if has_cli_script(&cwd) {
            return cwd;
        }
        if let Some(parent) = cwd.parent() {
            if has_cli_script(parent) {
                return parent.to_path_buf();
            }
        }
    }

    if let Some(manifest_dir) = option_env!("CARGO_MANIFEST_DIR") {
        let manifest_path = PathBuf::from(manifest_dir);
        if let Some(parent) = manifest_path.parent() {
            if has_cli_script(parent) {
                return parent.to_path_buf();
            }
        }
    }

    env::current_dir().unwrap_or_else(|_| PathBuf::from("."))
}

fn has_cli_script(dir: &Path) -> bool {
    dir.join("regex_core").join("cli.py").is_file()
}
