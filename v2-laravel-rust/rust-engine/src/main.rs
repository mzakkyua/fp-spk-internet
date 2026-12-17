//! CLI JSON Bridge untuk Subsistem Manajemen Model (Rust MADM Engine)
//! Menerima 1 payload JSON melalui stdin dan mengembalikan 1 respons JSON deterministik di stdout.

mod engine;

use engine::{
    calculate_ahp, calculate_saw, default_ahp_matrix, run_all_scenarios, run_goal_seeking,
    run_sensitivity_analysis, run_what_if_analysis, Alternative,
};
use serde::{Deserialize, Serialize};
use std::collections::BTreeMap;
use std::io::{self, Read};

#[derive(Debug, Deserialize)]
#[serde(tag = "command", rename_all = "snake_case")]
enum Request {
    DefaultAhp,
    Ahp {
        pairwise_matrix: Option<Vec<Vec<f64>>>,
        expected_n: Option<usize>,
    },
    Saw {
        alternatives: Vec<Alternative>,
        weights: Option<Vec<f64>>,
    },
    WhatIf {
        alternatives: Vec<Alternative>,
        weights: Option<Vec<f64>>,
        target_kode: String,
        changes: BTreeMap<String, f64>,
    },
    Sensitivity {
        alternatives: Vec<Alternative>,
        baseline_weights: Option<Vec<f64>>,
        scenario_key: Option<String>,
        custom_weights: Option<Vec<f64>>,
    },
    Scenarios {
        alternatives: Vec<Alternative>,
        baseline_weights: Option<Vec<f64>>,
    },
    GoalSeeking {
        alternatives: Vec<Alternative>,
        weights: Option<Vec<f64>>,
        target_kode: Option<String>,
        rival_kode: Option<String>,
        criterion_field: String,
        win_margin: Option<f64>,
    },
}

#[derive(Debug, Serialize)]
struct Response<T: Serialize> {
    ok: bool,
    #[serde(skip_serializing_if = "Option::is_none")]
    data: Option<T>,
    #[serde(skip_serializing_if = "Option::is_none")]
    error: Option<String>,
}

fn dispatch(input: &str) -> Result<serde_json::Value, String> {
    let req: Request =
        serde_json::from_str(input).map_err(|e| format!("Payload JSON tidak valid: {}", e))?;

    match req {
        Request::DefaultAhp => {
            let m = default_ahp_matrix();
            let res = calculate_ahp(Some(&m), Some(5))?;
            serde_json::to_value(res).map_err(|e| e.to_string())
        }
        Request::Ahp {
            pairwise_matrix,
            expected_n,
        } => {
            let res = calculate_ahp(pairwise_matrix.as_deref(), expected_n.or(Some(5)))?;
            serde_json::to_value(res).map_err(|e| e.to_string())
        }
        Request::Saw {
            alternatives,
            weights,
        } => {
            let res = calculate_saw(&alternatives, weights.as_deref())?;
            serde_json::to_value(res).map_err(|e| e.to_string())
        }
        Request::WhatIf {
            alternatives,
            weights,
            target_kode,
            changes,
        } => {
            let res = run_what_if_analysis(&alternatives, weights.as_deref(), &target_kode, &changes)?;
            serde_json::to_value(res).map_err(|e| e.to_string())
        }
        Request::Sensitivity {
            alternatives,
            baseline_weights,
            scenario_key,
            custom_weights,
        } => {
            let res = run_sensitivity_analysis(
                &alternatives,
                baseline_weights.as_deref(),
                scenario_key.as_deref(),
                custom_weights.as_deref(),
            )?;
            serde_json::to_value(res).map_err(|e| e.to_string())
        }
        Request::Scenarios {
            alternatives,
            baseline_weights,
        } => {
            let res = run_all_scenarios(&alternatives, baseline_weights.as_deref())?;
            serde_json::to_value(res).map_err(|e| e.to_string())
        }
        Request::GoalSeeking {
            alternatives,
            weights,
            target_kode,
            rival_kode,
            criterion_field,
            win_margin,
        } => {
            let res = run_goal_seeking(
                &alternatives,
                weights.as_deref(),
                target_kode.as_deref(),
                rival_kode.as_deref(),
                &criterion_field,
                win_margin.unwrap_or(0.0001),
            )?;
            serde_json::to_value(res).map_err(|e| e.to_string())
        }
    }
}

fn main() {
    let mut input = String::new();
    if let Err(e) = io::stdin().read_to_string(&mut input) {
        let resp = Response::<serde_json::Value> {
            ok: false,
            data: None,
            error: Some(format!("Gagal membaca stdin: {}", e)),
        };
        println!("{}", serde_json::to_string(&resp).unwrap());
        std::process::exit(1);
    }

    match dispatch(&input) {
        Ok(data) => {
            let resp = Response {
                ok: true,
                data: Some(data),
                error: None,
            };
            println!("{}", serde_json::to_string(&resp).unwrap());
        }
        Err(err) => {
            let resp = Response::<serde_json::Value> {
                ok: false,
                data: None,
                error: Some(err),
            };
            println!("{}", serde_json::to_string(&resp).unwrap());
            std::process::exit(2);
        }
    }
}
