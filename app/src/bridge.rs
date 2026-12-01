use serde::de::DeserializeOwned;
use serde::Deserialize;
use serde_json::{json, Value};
use std::env;
use std::io::{ErrorKind, Write};
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};

#[derive(Clone, Deserialize)]
pub struct MatchResult {
    pub start: usize,
    pub end: usize,
    pub text: String,
    pub line: usize,
    pub col: usize,
}

#[derive(Deserialize)]
pub struct SearchResponse {
    pub count: usize,
    pub matches: Vec<MatchResult>,
}

#[derive(Deserialize)]
pub struct ReplaceResponse {
    pub text: String,
    pub count: usize,
}

#[derive(Clone, Copy, Deserialize)]
pub struct AutomataStats {
    pub nfa_states: usize,
    pub dfa_states: usize,
    pub min_dfa_states: usize,
}

#[derive(Deserialize)]
pub struct AutomataResponse {
    pub nfa_table: String,
    pub dfa_table: String,
    pub min_dfa_table: String,
    pub stats: AutomataStats,
}

#[derive(Clone, Copy, Default, Deserialize)]
pub struct TextStatsResponse {
    pub lines: usize,
    pub words: usize,
    pub chars: usize,
}

pub struct PythonBridge {
    core_dir: PathBuf,
    python_override: Option<String>,
}

impl PythonBridge {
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

    pub fn search(&self, pattern: &str, text: &str, minimize: bool) -> Result<SearchResponse, String> {
        self.call(json!({ "cmd": "search", "pattern": pattern, "text": text, "minimize": minimize }))
    }

    pub fn replace_one(
        &self,
        pattern: &str,
        text: &str,
        replacement: &str,
        index: usize,
        minimize: bool,
    ) -> Result<ReplaceResponse, String> {
        self.call(json!({
            "cmd": "replace_one",
            "pattern": pattern,
            "text": text,
            "replacement": replacement,
            "index": index,
            "minimize": minimize,
        }))
    }

    pub fn replace_all(
        &self,
        pattern: &str,
        text: &str,
        replacement: &str,
        minimize: bool,
    ) -> Result<ReplaceResponse, String> {
        self.call(json!({
            "cmd": "replace_all",
            "pattern": pattern,
            "text": text,
            "replacement": replacement,
            "minimize": minimize,
        }))
    }

    pub fn automata(&self, pattern: &str) -> Result<AutomataResponse, String> {
        self.call(json!({ "cmd": "automata", "pattern": pattern, "minimize": true }))
    }

    pub fn stats(&self, text: &str) -> Result<TextStatsResponse, String> {
        self.call(json!({ "cmd": "stats", "pattern": "", "text": text, "minimize": true }))
    }

    fn call<T: DeserializeOwned>(&self, req: Value) -> Result<T, String> {
        let cli_path = self.core_dir.join("regex_core").join("cli.py");
        if !cli_path.is_file() {
            return Err(format!("Không tìm thấy tệp cli.py tại: {}", cli_path.display()));
        }
        let payload = req.to_string();
        let stdout = self.invoke_python(&cli_path, &payload)?;
        let value: Value = serde_json::from_str(stdout.trim())
            .map_err(|e| format!("Phản hồi JSON từ cli.py không hợp lệ: {e}"))?;
        if !value.get("ok").and_then(Value::as_bool).unwrap_or(false) {
            let msg = value
                .get("error")
                .and_then(Value::as_str)
                .unwrap_or("Lỗi không xác định từ regex_core");
            return Err(msg.to_string());
        }
        serde_json::from_value(value).map_err(|e| format!("Lỗi đọc JSON từ cli.py: {e}"))
    }

    fn invoke_python(&self, cli_path: &Path, payload: &str) -> Result<String, String> {
        let mut candidates: Vec<&str> = Vec::with_capacity(3);
        if let Some(custom) = self.python_override.as_deref() {
            candidates.push(custom);
        }
        for fallback in ["python3", "python"] {
            if !candidates.contains(&fallback) {
                candidates.push(fallback);
            }
        }

        for python_cmd in &candidates {
            let mut child = match Command::new(python_cmd)
                .arg(cli_path)
                .current_dir(&self.core_dir)
                .stdin(Stdio::piped())
                .stdout(Stdio::piped())
                .stderr(Stdio::piped())
                .spawn()
            {
                Ok(child) => child,
                Err(e) if e.kind() == ErrorKind::NotFound => continue,
                Err(e) => return Err(format!("Không thể khởi chạy '{python_cmd}': {e}")),
            };

            let Some(mut stdin) = child.stdin.take() else {
                let _ = child.kill();
                return Err("Không thể mở stdin của tiến trình Python".to_string());
            };
            if let Err(e) = stdin.write_all(payload.as_bytes()) {
                let _ = child.kill();
                return Err(format!("Lỗi ghi dữ liệu vào stdin của cli.py: {e}"));
            }
            drop(stdin);

            let output = child
                .wait_with_output()
                .map_err(|e| format!("Lỗi chờ tiến trình Python kết thúc: {e}"))?;
            if !output.status.success() {
                let stderr = String::from_utf8_lossy(&output.stderr).trim().to_string();
                let detail = if stderr.is_empty() {
                    format!("mã thoát {:?}", output.status.code())
                } else {
                    stderr
                };
                return Err(format!("Tiến trình Python thất bại: {detail}"));
            }
            return String::from_utf8(output.stdout)
                .map_err(|e| format!("Đầu ra của cli.py không phải UTF-8 hợp lệ: {e}"));
        }

        Err(format!(
            "Không tìm thấy trình thông dịch Python (đã thử: {}). Hãy đặt biến môi trường REGEX_PYTHON.",
            candidates.join(", ")
        ))
    }
}

fn resolve_core_dir() -> PathBuf {
    if let Ok(dir) = env::var("REGEX_CORE_DIR") {
        let trimmed = dir.trim();
        if !trimmed.is_empty() {
            return PathBuf::from(trimmed);
        }
    }
    let has_cli = |dir: &Path| dir.join("regex_core").join("cli.py").is_file();
    if let Ok(cwd) = env::current_dir() {
        if has_cli(&cwd) {
            return cwd;
        }
        if let Some(parent) = cwd.parent().filter(|p| has_cli(p)) {
            return parent.to_path_buf();
        }
    }
    if let Some(parent) = option_env!("CARGO_MANIFEST_DIR")
        .and_then(|d| Path::new(d).parent())
        .filter(|p| has_cli(p))
    {
        return parent.to_path_buf();
    }
    env::current_dir().unwrap_or_else(|_| PathBuf::from("."))
}
