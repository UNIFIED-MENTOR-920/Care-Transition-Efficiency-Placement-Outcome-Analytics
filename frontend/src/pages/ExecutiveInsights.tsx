import React, { useRef } from 'react';
import { useQuery } from '@tanstack/react-query';
import { api } from '../services/api';
import { Card } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';
import { Button } from '../components/ui/Button';
import { FileText, Download, CheckCircle, Sparkles, Printer } from 'lucide-react';
import html2canvas from 'html2canvas';
import jsPDF from 'jspdf';

export const ExecutiveInsights: React.FC = () => {
  const reportRef = useRef<HTMLDivElement>(null);

  const { data: briefing, isLoading } = useQuery({
    queryKey: ['executiveBriefing'],
    queryFn: api.getExecutiveBriefing,
  });

  const keyInsights = briefing?.key_insights ?? [];
  const recommendations = briefing?.recommendations ?? [];

  const exportPDF = async () => {
    if (!reportRef.current) return;
    const canvas = await html2canvas(reportRef.current, { scale: 2 });
    const imgData = canvas.toDataURL('image/png');
    const pdf = new jsPDF('p', 'mm', 'a4');
    const pdfWidth = pdf.internal.pageSize.getWidth();
    const pdfHeight = (canvas.height * pdfWidth) / canvas.width;
    pdf.addImage(imgData, 'PNG', 0, 0, pdfWidth, pdfHeight);
    pdf.save(`CareFlow_Executive_Report_${new Date().toISOString().slice(0, 10)}.pdf`);
  };

  const exportCSV = async () => {
    const res = await api.getTimeSeries();
    const headers = ['Date', 'Apprehended_CBP', 'In_CBP_Custody', 'Transferred_Out_CBP', 'In_HHS_Care', 'Discharged_HHS', 'TER', 'DEI', 'Throughput'];
    const rows = (res?.series ?? []).map(s => [
      s.date, s.apprehended_cbp, s.in_cbp_custody, s.transferred_out_cbp, s.in_hhs_care, s.discharged_hhs, s.ter, s.dei, s.throughput
    ]);
    const csvContent = 'data:text/csv;charset=utf-8,' + [headers.join(','), ...rows.map(e => e.join(','))].join('\n');
    const encodedUri = encodeURI(csvContent);
    const link = document.createElement('a');
    link.setAttribute('href', encodedUri);
    link.setAttribute('download', `CareFlow_Analytics_Data_${new Date().toISOString().slice(0, 10)}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-extrabold text-gray-100">Executive Briefings & Export</h1>
          <p className="text-xs text-gray-400">Automated executive summaries, decision briefs, and exportable reports</p>
        </div>

        <div className="flex items-center gap-3">
          <Button variant="outline" size="sm" onClick={exportCSV} className="flex items-center gap-1.5">
            <Download className="w-4 h-4" />
            <span>Export CSV</span>
          </Button>

          <Button variant="primary" size="sm" onClick={exportPDF} className="flex items-center gap-1.5">
            <Printer className="w-4 h-4" />
            <span>Export PDF Brief</span>
          </Button>
        </div>
      </div>

      {/* Printable Report Container */}
      <div ref={reportRef} className="space-y-6 bg-[#0E1117] p-2">
        <Card className="border-brand-500/30">
          <div className="flex items-center justify-between mb-4 border-b border-white/10 pb-4">
            <div className="flex items-center gap-3">
              <div className="p-2.5 rounded-xl bg-brand-500/10 text-brand-500 border border-brand-500/20">
                <FileText className="w-6 h-6" />
              </div>
              <div>
                <h2 className="text-lg font-bold text-gray-100">Executive Summary & Intelligence Brief</h2>
                <p className="text-xs text-gray-400">Generated: {briefing?.generated_at ? new Date(briefing.generated_at).toLocaleString() : 'Live'}</p>
              </div>
            </div>
            <Badge variant="purple">CareFlow AI Core</Badge>
          </div>

          {isLoading ? (
            <div className="p-8 text-center text-brand-500 font-semibold animate-pulse">
              Synthesizing Executive Briefing...
            </div>
          ) : (
            <div className="space-y-6">
              <div className="p-4 rounded-xl bg-white/5 border border-white/10 text-sm leading-relaxed text-gray-200">
                {briefing?.summary_text}
              </div>

              {/* Key Insights */}
              <div>
                <h3 className="text-sm font-bold text-gray-100 mb-3 flex items-center gap-2">
                  <Sparkles className="w-4 h-4 text-teal-accent" />
                  <span>Key Insights & Findings</span>
                </h3>
                <div className="space-y-2">
                  {keyInsights.map((insight, idx) => (
                    <div key={idx} className="p-3 rounded-xl bg-white/5 border border-white/10 text-xs text-gray-300 flex items-start gap-2.5">
                      <CheckCircle className="w-4 h-4 text-teal-accent flex-shrink-0 mt-0.5" />
                      <span>{insight}</span>
                    </div>
                  ))}
                </div>
              </div>

              {/* Strategic Recommendations */}
              <div>
                <h3 className="text-sm font-bold text-gray-100 mb-3">Strategic Action Recommendations</h3>
                <div className="space-y-2">
                  {recommendations.map((rec, idx) => (
                    <div key={idx} className="p-3 rounded-xl bg-brand-500/10 border border-brand-500/20 text-xs text-gray-200 flex items-start gap-2.5">
                      <span className="w-5 h-5 rounded-full bg-brand-500 text-white font-bold flex items-center justify-center text-[10px] flex-shrink-0">
                        {idx + 1}
                      </span>
                      <span>{rec}</span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
        </Card>
      </div>
    </div>
  );
};
