import React, { useEffect, useState } from "react";
import { getKYCStatus, getApplicationDetails } from "../services/api";

function VerificationStatus({ applicationId, onBack }) {
  const [appData, setAppData] = useState(null);
  const [kycData, setKycData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const fetchDetails = async () => {
      try {
        const app = await getApplicationDetails(applicationId);
        setAppData(app.application);

        const kyc = await getKYCStatus(applicationId);
        setKycData(kyc);
      } catch (err) {
        setError("Failed to load verification details");
      } finally {
        setLoading(false);
      }
    };

    fetchDetails();
  }, [applicationId]);

  if (loading) return <div style={loadingStyle}>Loading verification details...</div>;

  const getStatusColor = (status) => {
    if (!status) return "#ffc107";
    const s = status.toLowerCase();
    if (s === "approved" || s === "completed" || s === "verified") return "#28a745";
    if (s === "rejected" || s === "failed") return "#dc3545";
    if (s === "pending") return "#ffc107";
    return "#17a2b8";
  };

  const VerificationCard = ({ title, status, details }) => (
    <div style={verificationCard}>
      <h5 style={cardTitle}>{title}</h5>
      <div style={{ ...statusIndicator, background: getStatusColor(status) }}>
        {status || "Pending"}
      </div>
      {details && (
        <div style={cardDetails}>
          {typeof details === 'object' ? (
            <pre style={{ fontSize: "11px", overflow: "auto", maxHeight: "150px" }}>
              {JSON.stringify(details, null, 2)}
            </pre>
          ) : (
            <p>{details}</p>
          )}
        </div>
      )}
    </div>
  );

  return (
    <div style={container}>
      <button onClick={onBack} style={backBtn}>← Back</button>

      <div style={header}>
        <h2 style={titleStyle}>Verification Status - {applicationId}</h2>
        <span style={overallStatus}>{appData?.status?.toUpperCase()}</span>
      </div>

      {error && <div style={errorBanner}>{error}</div>}

      {/* Summary Stats */}
      <div style={summaryGrid}>
        <VerificationCard
          title="📋 Application"
          status={appData?.status}
          details={`Type: ${appData?.account_type?.product || 'N/A'}`}
        />
        <VerificationCard
          title="🆔 KYC Verification"
          status={appData?.kyc_status}
          details={`Risk Level: ${kycData?.details?.risk_level || 'N/A'}`}
        />
        <VerificationCard
          title="🛡️ Fraud Detection"
          status={appData?.fraud_level}
          details={`Score: ${appData?.fraud_score || 0}`}
        />
        <VerificationCard
          title="🌐 AML Screening"
          status={appData?.aml_status}
          details={kycData?.details?.aml_status || 'Pending'}
        />
      </div>

      {/* Detailed KYC Info */}
      {kycData?.details?.verifications && (
        <div style={detailsSection}>
          <h4 style={sectionTitle}>KYC Verification Details</h4>
          <div style={verificationGrid}>
            {Object.entries(kycData.details.verifications).map(([key, value]) => (
              <div key={key} style={verificationItem}>
                <strong>{key}</strong>
                <p style={{ color: "#666", fontSize: "12px" }}>
                  {typeof value === 'object' ? (
                    value.status || JSON.stringify(value).substring(0, 50)
                  ) : (
                    value
                  )}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* PDF/EOD Result */}
      {appData?.status === "completed" && (
        <div style={reportSection}>
          <h4 style={sectionTitle}>📄 Generated Reports</h4>
          <button style={downloadBtn} onClick={() => window.open(`${process.env.REACT_APP_API_URL || "https://core-banking-system-1biy.onrender.com/api"}/reports/download/${applicationId}`)}>
            Download EOD Report PDF
          </button>
        </div>
      )}

      {/* Process Timeline */}
      <div style={detailsSection}>
        <h4 style={sectionTitle}>Process Timeline</h4>
        <div style={timelineContainer}>
          {[
            { label: "Application Submitted", date: appData?.created_at, done: !!appData?.created_at },
            { label: "OCR Processing", date: appData?.documents_processed_at, done: true },
            { label: "KYC Verification", date: kycData?.details?.timestamp, done: appData?.kyc_status === 'completed' },
            { label: "Fraud & AML Check", date: appData?.updated_at, done: true },
            { label: "Final Approval", date: appData?.status === 'approved' ? appData?.updated_at : null, done: appData?.status === 'approved' },
          ].map((item, i) => (
            <div key={i} style={timelineItem}>
              <div style={{ ...timelineCircle, background: item.done ? "#28a745" : "#ddd" }}></div>
              <div>
                <strong>{item.label}</strong>
                {item.date && <p style={timelineDate}>{new Date(item.date).toLocaleString()}</p>}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

// Styles
const container = { padding: "28px", background: "#f4f6fa", minHeight: "100vh" };
const backBtn = { padding: "8px 16px", background: "#6c757d", color: "#fff", border: "none", borderRadius: "6px", cursor: "pointer", marginBottom: "16px" };
const header = { display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "24px" };
const titleStyle = { color: "#003366", margin: 0 };
const overallStatus = { padding: "8px 16px", background: "#28a745", color: "#fff", borderRadius: "20px", fontSize: "12px", fontWeight: "600" };
const errorBanner = { background: "#fff3cd", border: "1px solid #ffc107", color: "#856404", padding: "12px 16px", borderRadius: "6px", marginBottom: "16px" };
const summaryGrid = { display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(250px, 1fr))", gap: "16px", marginBottom: "24px" };
const verificationCard = { background: "#fff", padding: "16px", borderRadius: "8px", boxShadow: "0 2px 8px rgba(0,0,0,0.07)" };
const cardTitle = { margin: "0 0 8px 0", color: "#003366", fontSize: "14px" };
const statusIndicator = { padding: "6px 12px", borderRadius: "6px", color: "#fff", fontWeight: "600", fontSize: "12px", textAlign: "center", marginBottom: "8px" };
const cardDetails = { fontSize: "12px", color: "#666" };
const detailsSection = { background: "#fff", padding: "20px", borderRadius: "8px", boxShadow: "0 2px 8px rgba(0,0,0,0.07)", marginBottom: "20px" };
const sectionTitle = { color: "#003366", marginTop: 0, marginBottom: "16px" };
const verificationGrid = { display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(200px, 1fr))", gap: "12px" };
const verificationItem = { padding: "12px", background: "#f8f9fa", borderRadius: "6px", border: "1px solid #e9ecef" };
const reportSection = { background: "#fff", padding: "20px", borderRadius: "8px", boxShadow: "0 2px 8px rgba(0,0,0,0.07)", marginBottom: "20px", textAlign: "center" };
const downloadBtn = { padding: "10px 20px", background: "#003366", color: "#fff", border: "none", borderRadius: "6px", cursor: "pointer", fontSize: "14px", fontWeight: "600" };
const timelineContainer = { display: "flex", flexDirection: "column", gap: "16px" };
const timelineItem = { display: "flex", gap: "12px", alignItems: "flex-start" };
const timelineCircle = { width: "24px", height: "24px", borderRadius: "50%", flexShrink: 0, marginTop: "2px" };
const timelineDate = { margin: "4px 0 0 0", fontSize: "11px", color: "#888" };
const loadingStyle = { display: "flex", justifyContent: "center", alignItems: "center", height: "100vh", fontSize: "16px", color: "#003366" };

export default VerificationStatus;
