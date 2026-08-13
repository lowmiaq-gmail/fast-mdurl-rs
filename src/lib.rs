use pyo3::exceptions::PyTypeError;
use pyo3::prelude::*;
use regex::Regex;
use std::collections::HashSet;
use std::sync::OnceLock;

const HEX: &[u8; 16] = b"0123456789ABCDEF";

fn is_hex(byte: u8) -> bool {
    byte.is_ascii_hexdigit()
}

fn pct(byte: u8, output: &mut String) {
    output.push('%');
    output.push(HEX[(byte >> 4) as usize] as char);
    output.push(HEX[(byte & 0x0f) as usize] as char);
}

#[pyfunction(signature = (string, exclude, *, keep_escaped=true))]
fn encode(string: &str, exclude: &str, keep_escaped: bool) -> String {
    let excluded: HashSet<char> = exclude.chars().collect();
    let bytes = string.as_bytes();
    let mut output = String::with_capacity(bytes.len());
    let mut index = 0;
    while index < bytes.len() {
        let byte = bytes[index];
        if keep_escaped
            && byte == b'%'
            && index + 2 < bytes.len()
            && is_hex(bytes[index + 1])
            && is_hex(bytes[index + 2])
        {
            output.push('%');
            output.push(bytes[index + 1] as char);
            output.push(bytes[index + 2] as char);
            index += 3;
            continue;
        }
        if byte.is_ascii_alphanumeric() || (byte.is_ascii() && excluded.contains(&(byte as char))) {
            output.push(byte as char);
            index += 1;
            continue;
        }
        if byte.is_ascii() {
            pct(byte, &mut output);
            index += 1;
            continue;
        }
        let ch = string[index..].chars().next().expect("valid UTF-8");
        let mut utf8 = [0u8; 4];
        for encoded in ch.encode_utf8(&mut utf8).bytes() {
            pct(encoded, &mut output);
        }
        index += ch.len_utf8();
    }
    output
}

fn decode_run(encoded: &str, excluded: &HashSet<u8>) -> String {
    let bytes = encoded.as_bytes();
    let mut decoded = String::new();
    let mut index = 0;
    while index < bytes.len() {
        let byte = u8::from_str_radix(&encoded[index + 1..index + 3], 16).expect("matched hex");
        if byte < 0x80 {
            if excluded.contains(&byte) {
                pct(byte, &mut decoded);
            } else {
                decoded.push(byte as char);
            }
            index += 3;
            continue;
        }

        let width = if byte & 0xe0 == 0xc0 {
            2
        } else if byte & 0xf0 == 0xe0 {
            3
        } else if byte & 0xf8 == 0xf0 {
            4
        } else {
            1
        };
        if width > 1 && index + width * 3 <= bytes.len() {
            let mut sequence = Vec::with_capacity(width);
            let mut valid = true;
            for offset in 0..width {
                let start = index + offset * 3;
                if bytes[start] != b'%' || !is_hex(bytes[start + 1]) || !is_hex(bytes[start + 2]) {
                    valid = false;
                    break;
                }
                let next =
                    u8::from_str_radix(&encoded[start + 1..start + 3], 16).expect("matched hex");
                if offset > 0 && next & 0xc0 != 0x80 {
                    valid = false;
                    break;
                }
                sequence.push(next);
            }
            if valid {
                match std::str::from_utf8(&sequence) {
                    Ok(value) => decoded.push_str(value),
                    Err(_) => decoded.extend(std::iter::repeat_n('\u{fffd}', width)),
                }
                index += width * 3;
                continue;
            }
        }
        decoded.push('\u{fffd}');
        index += 3;
    }
    decoded
}

#[pyfunction(signature = (string, exclude))]
fn decode(string: &str, exclude: &str) -> String {
    static RUN: OnceLock<Regex> = OnceLock::new();
    let pattern = RUN.get_or_init(|| Regex::new(r"(?i)(%[a-f0-9]{2})+").expect("valid regex"));
    let excluded: HashSet<u8> = exclude.bytes().collect();
    pattern
        .replace_all(string, |captures: &regex::Captures<'_>| {
            decode_run(&captures[0], &excluded)
        })
        .into_owned()
}

#[derive(Default)]
struct Parts {
    protocol: Option<String>,
    slashes: bool,
    auth: Option<String>,
    port: Option<String>,
    hostname: Option<String>,
    hash: Option<String>,
    search: Option<String>,
    pathname: Option<String>,
}

fn protocol_re() -> &'static Regex {
    static VALUE: OnceLock<Regex> = OnceLock::new();
    VALUE.get_or_init(|| Regex::new(r"(?i)^([a-z0-9.+-]+:)").expect("valid regex"))
}

fn simple_path_re() -> &'static Regex {
    static VALUE: OnceLock<Regex> = OnceLock::new();
    VALUE.get_or_init(|| Regex::new(r"^(//?[^/?\s][^?\s]*)(\?[^\s]*)?$").expect("valid regex"))
}

fn slashed_protocol(value: &str) -> bool {
    matches!(
        value,
        "http"
            | "https"
            | "ftp"
            | "gopher"
            | "file"
            | "http:"
            | "https:"
            | "ftp:"
            | "gopher:"
            | "file:"
    )
}

fn hostless_protocol(value: &str) -> bool {
    matches!(value, "javascript" | "javascript:")
}

fn parse_host(parts: &mut Parts, host: &str) {
    let mut hostname = host;
    if let Some(colon) = host.rfind(':') {
        let suffix = &host[colon + 1..];
        if suffix.bytes().all(|byte| byte.is_ascii_digit()) {
            if !suffix.is_empty() {
                parts.port = Some(suffix.to_string());
            }
            hostname = &host[..colon];
        }
    }
    if !hostname.is_empty() {
        parts.hostname = Some(hostname.to_string());
    }
}

fn parse_impl(url: &str, slashes_denote_host: bool) -> Parts {
    let mut parts = Parts::default();
    let mut rest = url.trim().to_string();

    if !slashes_denote_host && !url.contains('#') {
        if let Some(captures) = simple_path_re().captures(&rest) {
            parts.pathname = captures.get(1).map(|value| value.as_str().to_string());
            parts.search = captures.get(2).map(|value| value.as_str().to_string());
            return parts;
        }
    }

    let mut proto = String::new();
    let mut lower_proto = String::new();
    if let Some(value) = protocol_re().find(&rest) {
        proto = value.as_str().to_string();
        lower_proto = proto.to_lowercase();
        parts.protocol = Some(proto.clone());
        rest = rest[value.end()..].to_string();
    }

    let has_auth_host_shape = rest
        .strip_prefix("//")
        .and_then(|value| value.split(['/', '?', '#']).next())
        .is_some_and(|prefix| prefix.contains('@'));
    if slashes_denote_host || !proto.is_empty() || has_auth_host_shape {
        let slashes = rest.starts_with("//");
        if slashes && (proto.is_empty() || !hostless_protocol(&proto)) {
            rest = rest[2..].to_string();
            parts.slashes = true;
        }
    }

    if !hostless_protocol(&proto)
        && (parts.slashes || (!proto.is_empty() && !slashed_protocol(&proto)))
    {
        let host_ending = rest.find(['/', '?', '#']);
        let at = match host_ending {
            Some(end) => rest[..=end].rfind('@'),
            None => rest.rfind('@'),
        };
        if let Some(index) = at {
            parts.auth = Some(rest[..index].to_string());
            rest = rest[index + 1..].to_string();
        }

        const NON_HOST: &[char] = &[
            '%', '/', '?', ';', '#', '\'', '{', '}', '|', '\\', '^', '`', '<', '>', '"', ' ', '\r',
            '\n', '\t',
        ];
        let mut host_end = rest.find(NON_HOST).unwrap_or(rest.len());
        if host_end > 0 && rest.as_bytes()[host_end - 1] == b':' {
            host_end -= 1;
        }
        let host = rest[..host_end].to_string();
        rest = rest[host_end..].to_string();
        parse_host(&mut parts, &host);
        if parts.hostname.is_none() {
            parts.hostname = Some(String::new());
        }

        let mut hostname = parts.hostname.take().unwrap_or_default();
        let ipv6 = hostname.starts_with('[') && hostname.ends_with(']');
        if !ipv6 {
            let hostparts: Vec<&str> = hostname.split('.').collect();
            let mut valid = Vec::new();
            for (index, part) in hostparts.iter().enumerate() {
                if part.is_empty()
                    || (part.len() <= 63
                        && part
                            .chars()
                            .all(|ch| ch.is_ascii_alphanumeric() || matches!(ch, '+' | '_' | '-')))
                    || !part.is_ascii()
                {
                    valid.push(*part);
                    continue;
                }
                let split = part
                    .char_indices()
                    .find(|(_, ch)| !ch.is_ascii_alphanumeric() && !matches!(ch, '+' | '_' | '-'))
                    .map(|(position, _)| position)
                    .unwrap_or(part.len());
                valid.push(&part[..split]);
                let mut remainder = Vec::new();
                if split < part.len() {
                    remainder.push(&part[split..]);
                }
                remainder.extend_from_slice(&hostparts[index + 1..]);
                if !remainder.is_empty() {
                    rest = format!("{}{}", remainder.join("."), rest);
                }
                break;
            }
            hostname = valid.join(".");
        }
        if hostname.len() > 255 {
            hostname.clear();
        }
        if ipv6 {
            hostname = hostname[1..hostname.len() - 1].to_string();
        }
        parts.hostname = Some(hostname);
    }

    if let Some(index) = rest.find('#') {
        parts.hash = Some(rest[index..].to_string());
        rest.truncate(index);
    }
    if let Some(index) = rest.find('?') {
        parts.search = Some(rest[index..].to_string());
        rest.truncate(index);
    }
    if !rest.is_empty() {
        parts.pathname = Some(rest);
    }
    if slashed_protocol(&lower_proto)
        && parts
            .hostname
            .as_deref()
            .is_some_and(|host| !host.is_empty())
        && parts.pathname.is_none()
    {
        parts.pathname = Some(String::new());
    }
    parts
}

#[pyfunction(signature = (url, *, slashes_denote_host=false))]
#[allow(clippy::type_complexity)]
fn parse_parts(
    url: &Bound<'_, PyAny>,
    slashes_denote_host: bool,
) -> PyResult<(
    Option<String>,
    bool,
    Option<String>,
    Option<String>,
    Option<String>,
    Option<String>,
    Option<String>,
    Option<String>,
)> {
    let value: String = url
        .extract()
        .map_err(|_| PyTypeError::new_err("url must be str or URL"))?;
    let parts = parse_impl(&value, slashes_denote_host);
    Ok((
        parts.protocol,
        parts.slashes,
        parts.auth,
        parts.port,
        parts.hostname,
        parts.hash,
        parts.search,
        parts.pathname,
    ))
}

#[pymodule]
fn _native(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(encode, module)?)?;
    module.add_function(wrap_pyfunction!(decode, module)?)?;
    module.add_function(wrap_pyfunction!(parse_parts, module)?)?;
    Ok(())
}
