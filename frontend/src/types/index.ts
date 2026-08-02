export interface ProfileData {
  raw_rows: number;
  raw_cols: number;
  clean_rows: number;
  clean_cols: number;
  completeness_pct: number;
  quality_grade: string;
  quality_score: number;
  date_min: string;
  date_max: string;
}

export interface LatestMetrics {
  date: string;
  apprehended_cbp: number;
  in_cbp_custody: number;
  transferred_out_cbp: number;
  in_hhs_care: number;
  discharged_hhs: number;
  transfer_efficiency_ratio: number;
  discharge_effectiveness_index: number;
  pipeline_throughput: number;
  backlog_accumulation_rate: number;
  care_load_ratio: number;
  net_flow: number;
  capacity_utilization: number;
  backlog_severity: string;
}

export interface AnalyticsSummaryResponse {
  profile: ProfileData;
  latest_metrics: LatestMetrics;
  totals: {
    total_apprehensions: number;
    total_transfers: number;
    total_discharges: number;
    peak_hhs_care: number;
    peak_cbp_custody: number;
  };
}

export interface TimeSeriesRecord {
  date: string;
  apprehended_cbp: number;
  in_cbp_custody: number;
  transferred_out_cbp: number;
  in_hhs_care: number;
  discharged_hhs: number;
  apprehended_ma7: number;
  in_cbp_ma7: number;
  transferred_ma7: number;
  in_hhs_ma7: number;
  discharged_ma7: number;
  ter: number;
  dei: number;
  throughput: number;
  backlog_rate: number;
  net_flow: number;
  capacity_utilization: number;
}

export interface ForecastResponse {
  target: string;
  horizon_days: number;
  dates: string[];
  damped_holt: {
    values: number[];
    upper_95: number[];
    lower_95: number[];
  };
  linear_trend: {
    values: number[];
    r2_score: number;
  };
  random_forest: {
    values: number[];
  };
  xgboost: {
    values: number[];
  };
  ensemble_mean: number[];
}

export interface OperationalAlert {
  id: string;
  severity: 'CRITICAL' | 'HIGH' | 'MEDIUM' | 'LOW';
  metric: string;
  current_value: number;
  threshold: number;
  message: string;
}

export interface ExecutiveBriefing {
  generated_at: string;
  summary_text: string;
  metrics: Record<string, any>;
  key_insights: string[];
  recommendations: string[];
}
