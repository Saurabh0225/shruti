import React, { useEffect, useState } from "react";
import { getApplicationDetails, getKYCStatus } from "../services/api";

function StatusPage({ appId, applicants, accountType, resetApp }) {

  const app = applicants[0] || {};

  
  const name =
    app.fullName ||
    `${app.surname || ""} ${app.firstName || ""}`.trim() ||
    "—";

  const today    = new Date().toLocaleString("en-IN", {
    weekday: "long", year: "numeric", month: "long",
    day: "numeric", hour: "2-digit", minute: "2-digit",
  });

  const [statusData, setStatusData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const productLabel = () => {
    if (!accountType?.product) return "—";
    if (accountType.product === "CASA") return `CASA — ${accountType.type || ""}`;
    if (accountType.product === "TD")   return "Fixed Deposit";
    if (accountType.product === "RD")   return "Recurring Deposit";
    return accountType.product;
  };

  const copyId = () => {
    navigator.clipboard?.writeText(appId).then(() => alert("Application ID copied!"));
  };

  useEffect(() => {
    const fetchStatus = async () => {
      if (!appId) return;
      setLoading(true);
      setError(null);
      try {
        const application = await getApplicationDetails(appId);
        const kyc = await getKYCStatus(appId);
        setStatusData({ application: application.application, kyc: kyc });
      } catch (err) {
        setError(err.message || "Unable to fetch application status");
      } finally {
        setLoading(false);
      }
    };
    fetchStatus();
  }, [appId]);

  
  return (
    <div style={s.wrapper}>
      <div style={s.card}>

        {}
        <div style={s.successRing}>
          <div style={s.successCircle}>✓</div>
        </div>

        <h2 style={s.successTitle}>Application Submitted!</h2>
        <p style={s.successSub}>
          Your application has been received and is under review.
        </p>

        {}
        <div style={s.idBox}>
          <div style={s.idLabel}>Application ID</div>
          <div style={s.idRow}>
            <span style={s.idValue}>{appId}</span>
            <button onClick={copyId} style={s.copyBtn} title="Copy ID">
              📋
            </button>
          </div>
        </div>

        {}
        <div style={s.detailsBox}>
          {error ? (
            <div style={{ padding: "16px", color: "#b91c1c" }}>{error}</div>
          ) : loading ? (
            <div style={{ padding: "16px", color: "#374151" }}>Loading status…</div>
          ) : (
            [
              { label: "Applicant Name", value: statusData?.application?.personal_info?.firstName ? `${statusData.application.personal_info.firstName} ${statusData.application.personal_info.surname || ""}`.trim() : name },
              { label: "Product",        value: productLabel() },
              { label: "Branch",         value: app.branch || statusData?.application?.personal_info?.branch || "—" },
              { label: "Submitted On",   value: today },
              { label: "Status",         value: statusData?.application?.status || "Under Review" },
              { label: "KYC",            value: statusData?.kyc?.status || "pending" },
            ].map(({ label, value }) => (
              <div key={label} style={s.detailRow}>
                <span style={s.detailLabel}>{label}</span>
                {label === "Status" ? (
                  <span style={s.statusBadge}>{value}</span>
                ) : (
                  <span style={s.detailValue}>{value}</span>
                )}
              </div>
            ))
          )}
        </div>

        {}
        <div style={s.timelineBox}>
          <div style={s.timelineTitle}>What happens next?</div>
          {[
            { step: "Application Received",        done: true,  desc: "Your application ID has been generated" },
            { step: "KYC Verification",            done: false, desc: "Documents will be verified within 24 hours" },
            { step: "Bank Review",                 done: false, desc: "Manager will review and approve the application" },
            { step: "Account / Disbursement",      done: false, desc: "Account opened or loan disbursed upon approval" },
          ].map(({ step, done, desc }, i) => (
            <div key={i} style={s.timelineItem}>
              <div style={s.timelineLeft}>
                <div style={{ ...s.timelineDot, background: done ? "#16a34a" : "#d1d5db" }}>
                  {done ? "✓" : i + 1}
                </div>
                {i < 3 && <div style={{ ...s.timelineLine, background: done ? "#16a34a" : "#e5e7eb" }} />}
              </div>
              <div style={s.timelineContent}>
                <div style={{ ...s.timelineStep, color: done ? "#16a34a" : "#374151" }}>{step}</div>
                <div style={s.timelineDesc}>{desc}</div>
              </div>
            </div>
          ))}
        </div>

        {}
        <div style={s.btnRow}>
          <button onClick={() => window.print()} style={s.outlineBtn}>
            🖨 Print
          </button>
          <button onClick={() => { resetApp(); window.location.reload(); }} style={s.primaryBtn}>
            🏠 Go to Dashboard
          </button>
        </div>
        <div style={{ marginTop: "12px" }}>
          <button onClick={resetApp} style={{ ...s.outlineBtn, width: "100%", borderColor: "#16a34a", color: "#16a34a" }}>
            + New Application
          </button>
        </div>

        {}
        <div style={s.footerNote}>
          Keep your Application ID safe. You can use it to track the status
          at any branch or via our banking portal.
        </div>

      </div>
    </div>
  );
}

const s = {
  wrapper: { display: "flex", justifyContent: "center", padding: "8px 0" },
  card: {
    width: "100%", maxWidth: "540px", background: "#fff",
    borderRadius: "12px", padding: "36px 32px",
    border: "1px solid #e5e7eb", boxShadow: "0 1px 4px rgba(0,0,0,0.06)",
    textAlign: "center",
  },

  successRing: {
    width: "72px", height: "72px", borderRadius: "50%",
    background: "#dcfce7", border: "4px solid #bbf7d0",
    display: "flex", alignItems: "center", justifyContent: "center",
    margin: "0 auto 16px",
  },
  successCircle: {
    width: "48px", height: "48px", borderRadius: "50%",
    background: "#16a34a", color: "#fff", fontSize: "22px",
    display: "flex", alignItems: "center", justifyContent: "center",
    fontWeight: 700,
  },
  successTitle: { fontSize: "20px", fontWeight: 700, color: "#0a2540", margin: "0 0 6px" },
  successSub:   { fontSize: "13px", color: "#6b7280", margin: "0 0 20px" },

  idBox: {
    background: "#f9fafb", border: "1px solid #e5e7eb", borderRadius: "8px",
    padding: "14px 16px", marginBottom: "20px",
  },
  idLabel: { fontSize: "11px", color: "#9ca3af", fontWeight: 600, textTransform: "uppercase", letterSpacing: "0.08em", marginBottom: "6px" },
  idRow:   { display: "flex", alignItems: "center", justifyContent: "center", gap: "10px" },
  idValue: { fontSize: "18px", fontWeight: 700, color: "#0a2540", letterSpacing: "0.05em" },
  copyBtn: { background: "none", border: "none", cursor: "pointer", fontSize: "16px", padding: "2px 6px" },

  detailsBox: {
    textAlign: "left", border: "1px solid #e5e7eb", borderRadius: "8px",
    overflow: "hidden", marginBottom: "20px",
  },
  detailRow: {
    display: "flex", justifyContent: "space-between", alignItems: "center",
    padding: "9px 14px", borderBottom: "1px solid #f3f4f6",
  },
  detailLabel: { fontSize: "12px", color: "#6b7280", fontWeight: 500 },
  detailValue: { fontSize: "13px", color: "#111827", fontWeight: 500, textAlign: "right", maxWidth: "60%" },
  statusBadge: {
    fontSize: "12px", background: "#fef9c3", color: "#854d0e",
    padding: "3px 10px", borderRadius: "12px", fontWeight: 600,
  },

  timelineBox: {
    textAlign: "left", background: "#f9fafb", borderRadius: "8px",
    padding: "16px", marginBottom: "20px",
  },
  timelineTitle: { fontSize: "12px", fontWeight: 600, color: "#374151", marginBottom: "14px", textTransform: "uppercase", letterSpacing: "0.06em" },
  timelineItem:  { display: "flex", gap: "12px", marginBottom: "4px" },
  timelineLeft:  { display: "flex", flexDirection: "column", alignItems: "center" },
  timelineDot: {
    width: "24px", height: "24px", borderRadius: "50%", color: "#fff",
    fontSize: "10px", fontWeight: 700, display: "flex",
    alignItems: "center", justifyContent: "center", flexShrink: 0,
  },
  timelineLine: { width: "2px", flex: 1, minHeight: "16px", margin: "3px 0" },
  timelineContent: { paddingBottom: "14px" },
  timelineStep:    { fontSize: "13px", fontWeight: 600, marginBottom: "2px" },
  timelineDesc:    { fontSize: "11px", color: "#9ca3af" },

  btnRow: { display: "flex", gap: "10px", marginBottom: "16px" },
  outlineBtn: {
    flex: 1, padding: "11px", border: "1px solid #d1d5db", borderRadius: "8px",
    background: "transparent", fontSize: "13px", fontWeight: 500,
    cursor: "pointer", color: "#374151",
  },
  primaryBtn: {
    flex: 1, padding: "11px", border: "none", borderRadius: "8px",
    background: "#0a2540", color: "#fff", fontSize: "13px",
    fontWeight: 600, cursor: "pointer",
  },

  footerNote: {
    fontSize: "11px", color: "#9ca3af", lineHeight: "1.6",
    background: "#f9fafb", borderRadius: "6px", padding: "10px 14px",
  },
};

export default StatusPage;
