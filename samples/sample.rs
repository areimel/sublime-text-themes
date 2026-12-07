//! Kestrel-7 signal monitor: ingestion and scoring.
#![allow(dead_code)]

use std::str::FromStr;

/// Noise floor in dBm.
const NOISE_FLOOR: f64 = -97.5;
static STATION: &str = "kestrel-7";

/// Frequency band.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Band {
    Hf,
    Vhf,
    Uhf,
}

#[derive(Debug, Clone, PartialEq)]
pub struct Sighting<'a> {
    pub band: Band,
    pub freq_mhz: f32,
    pub power_dbm: f64,
    pub note: &'a str,
}

/* Block comment: parsing is strict; malformed lines are errors. */
impl FromStr for Band {
    type Err = String;

    fn from_str(s: &str) -> Result<Self, Self::Err> {
        match s.trim().to_ascii_uppercase().as_str() {
            "HF" => Ok(Band::Hf),
            "VHF" => Ok(Band::Vhf),
            "UHF" => Ok(Band::Uhf),
            other => Err(format!("unknown band '{other}'")),
        }
    }
}

/// Parses `"VHF 145.500 -61.2 note"`.
pub fn parse_line(line: &str) -> Result<Sighting<'_>, String> {
    let mut parts = line.split_whitespace();
    let band = parts.next().ok_or("missing band")?.parse::<Band>()?;
    let freq_mhz = parts
        .next()
        .ok_or("missing freq")?
        .parse::<f32>()
        .map_err(|e| format!("{e}"))?;
    let power_dbm = parts.next().unwrap_or("-120").parse::<f64>().unwrap_or(NOISE_FLOOR);
    let note = parts.next().unwrap_or("");
    Ok(Sighting { band, freq_mhz, power_dbm, note })
}

pub fn is_hot(s: &Sighting) -> bool {
    s.power_dbm > NOISE_FLOOR && s.freq_mhz >= 1.0e2
}

#[deprecated(since = "0.4.0", note = "use parse_line")]
pub fn legacy_parse(line: &str) -> Option<f64> {
    line.split(' ').nth(2)?.parse().ok()
}

fn main() {
    let raw = r"VHF 145.500 -61.2 ridge";
    let escaped = "tab\there\nnewline \u{2713} \"quoted\"";
    let ratio = 1_000_000_u64 as f64 / 3.0;
    match parse_line(raw) {
        Ok(s) if is_hot(&s) => println!("{STATION}: hot {:?} {:.1}", s.band, s.power_dbm),
        Ok(_) => {}
        Err(e) => eprintln!("error: {e}"),
    }
    let flag = true && !false;
    let nothing: Option<u8> = None;
    println!("{escaped} {ratio:.3} {flag} {nothing:?} {:#x}", 0xFFu8);
    let _c = 'K';
}
