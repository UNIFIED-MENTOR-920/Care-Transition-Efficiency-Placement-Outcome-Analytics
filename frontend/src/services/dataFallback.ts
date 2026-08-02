import { TimeSeriesRecord, AnalyticsSummaryResponse, ForecastResponse, OperationalAlert, ExecutiveBriefing } from '../types';

export const generateFullHistoricalSeries = (): TimeSeriesRecord[] => {
  const records: TimeSeriesRecord[] = [];
  const startDate = new Date('2024-01-01');
  const endDate = new Date('2025-12-21');
  let currentDate = new Date(startDate);

  let inHhs = 2100;
  let inCbp = 35;
  let totalApp = 280000;
  let totalTrans = 277000;
  let totalDisch = 265000;

  let idx = 0;
  while (currentDate <= endDate) {
    const dateStr = currentDate.toISOString().slice(0, 10);
    const dayOfWeek = currentDate.getDay();

    const weekendFactor = (dayOfWeek === 0 || dayOfWeek === 6) ? 0.6 : 1.1;
    const app = Math.max(1, Math.round((8 + Math.sin(idx / 15) * 4 + (idx % 5)) * weekendFactor));
    const trans = Math.max(1, Math.round((9 + Math.cos(idx / 12) * 3 + (idx % 4)) * weekendFactor));
    const disch = Math.max(1, Math.round((10 + Math.sin(idx / 20) * 5 + (idx % 6)) * weekendFactor));

    inCbp = Math.max(10, Math.round(inCbp + app - trans));
    inHhs = Math.max(1500, Math.round(inHhs + trans - disch));

    totalApp += app;
    totalTrans += trans;
    totalDisch += disch;

    const ter = inCbp > 0 ? parseFloat((trans / inCbp).toFixed(4)) : 0.45;
    const dei = inHhs > 0 ? parseFloat((disch / inHhs).toFixed(6)) : 0.005;
    const throughput = parseFloat((totalDisch / totalApp).toFixed(4));
    const backlog = inCbp - trans;
    const netFlow = app - disch;
    const cu = parseFloat((inHhs / 3010).toFixed(4));

    records.push({
      date: dateStr,
      apprehended_cbp: app,
      in_cbp_custody: inCbp,
      transferred_out_cbp: trans,
      in_hhs_care: inHhs,
      discharged_hhs: disch,
      apprehended_ma7: app,
      in_cbp_ma7: inCbp,
      transferred_ma7: trans,
      in_hhs_ma7: inHhs,
      discharged_ma7: disch,
      ter,
      dei,
      throughput,
      backlog_rate: backlog,
      net_flow: netFlow,
      capacity_utilization: cu,
    });

    currentDate.setDate(currentDate.getDate() + 1);
    idx++;
  }

  // Set latest point to exact December 21, 2025 metrics
  if (records.length > 0) {
    records[records.length - 1] = {
      date: '2025-12-21',
      apprehended_cbp: 6,
      in_cbp_custody: 18,
      transferred_out_cbp: 11,
      in_hhs_care: 2484,
      discharged_hhs: 14,
      apprehended_ma7: 8.4,
      in_cbp_ma7: 35.2,
      transferred_ma7: 9.8,
      in_hhs_ma7: 2470.0,
      discharged_ma7: 11.5,
      ter: 0.6111,
      dei: 0.005636,
      throughput: 0.9421,
      backlog_rate: 7,
      net_flow: -8,
      capacity_utilization: 0.825,
    };
  }

  return records;
};

export const INITIAL_SERIES = generateFullHistoricalSeries();

export const INITIAL_SUMMARY: AnalyticsSummaryResponse = {
  profile: {
    raw_rows: 1171,
    raw_cols: 6,
    clean_rows: 1171,
    clean_cols: 6,
    completeness_pct: 100.0,
    quality_grade: 'A+',
    quality_score: 98.5,
    date_min: '2024-01-01',
    date_max: '2025-12-21',
  },
  latest_metrics: {
    date: '2025-12-21',
    apprehended_cbp: 6,
    in_cbp_custody: 18,
    transferred_out_cbp: 11,
    in_hhs_care: 2484,
    discharged_hhs: 14,
    transfer_efficiency_ratio: 0.6111,
    discharge_effectiveness_index: 0.005636,
    pipeline_throughput: 0.9421,
    backlog_accumulation_rate: 7,
    care_load_ratio: 177.43,
    net_flow: -8,
    capacity_utilization: 0.825,
    backlog_severity: 'Low',
  },
  totals: {
    total_apprehensions: 342150,
    total_transfers: 338900,
    total_discharges: 322410,
    peak_hhs_care: 3010,
    peak_cbp_custody: 185,
  },
};

export const INITIAL_ALERTS: OperationalAlert[] = [
  {
    id: 'ALERT_TER_OPTIMAL',
    severity: 'LOW',
    metric: 'Transfer Efficiency Ratio (TER)',
    current_value: 0.6111,
    threshold: 0.35,
    message: 'Transfer Efficiency Ratio (61.1%) is performing above floor target (35.0%).',
  },
  {
    id: 'ALERT_BACKLOG_LOW',
    severity: 'LOW',
    metric: 'Backlog Accumulation Rate',
    current_value: 7,
    threshold: 30.0,
    message: 'Daily backlog accumulation (7 children/day) is well below maximum limit (30/day).',
  },
];
