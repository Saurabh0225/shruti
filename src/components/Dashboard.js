 import React, { useEffect, useState } from "react"; 
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, Legend
} from "recharts";

const API_URL = process.env.REACT_APP_API_URL || "https://core-banking-system-1biy.onrender.com/api";

const PIE_COLORS = ["#28a745", "#ffc107"];

function Dashboard({ onNavigate }) {

  const [dashData, setDashData] = useState(null);
  const [loading, setLoading]   = useState(true);
  const [error, setError]       = useState("");

  const name  = localStorage.getItem("name") || "User";
  const role  = localStorage.getItem("role") || "";
  const token = localStorage.getItem("token");

  useEffect(() => {
    const fetchDashboard = async () => {
      try {
        const res = await fetch(`${API_URL}/dashboard`, {
          headers: { Authorization: `Bearer ${token}` }
        });

        if (!res.ok) throw new Error("Failed to fetch dashboard data");

        const data = await res.json();
        setDashData(data);
      } catch (err) {
        setError("Could not load dashboard. Please try again.");
        
        setDashData({
          totalAccounts:     142,
          todayAccounts:     8,
          yesterdayAccounts: 5,
          kycCompleted:      98,
          kycPending:        44,
          chartData: [
            { date: "Apr 25", accounts: 4 },
            { date: "Apr 26", accounts: 7 },
            { date: "Apr 27", accounts: 3 },
            { date: "Apr 28", accounts: 9 },
            { date: "Apr 29", accounts: 5 },
            { date: "Apr 30", accounts: 6 },
            { date: "May 01", accounts: 8 }
          ],
          recentApplications: []
        });
      } finally {
        setLoading(false);
      }
    };

    fetchDashboard();
  }, [token]);

  if (loading) return <div style={loadingStyle}>Loading Dashboard...</div>;

  const d = dashData || {};
  const kycPieData = [
    { name: "KYC Completed", value: d.kycCompleted || 0 },
    { name: "KYC Pending",   value: d.kycPending   || 0 }
  ];

  return (
    <div style={container}>

      {}
      <div style={header}>
        <div>
          <h2 style={welcomeText}>Welcome back, {name} 👋</h2>
          <p style={roleText}>Role: {role}</p>
        </div>
        <button style={newAppBtn} onClick={() => onNavigate && onNavigate("newAccount")}>
          + New Application
        </button>
      </div>

      {}
      {error && <div style={errorBanner}>⚠ {error} (showing sample data)</div>}

      {}
      {role === "Customer" ? (
        <div style={statsGrid}>
          <StatCard label="Available Balance" value="₹ 45,230" color="#003366" icon="💰" />
          <StatCard label="Recent Transactions" value="4" color="#17a2b8" icon="↔️" />
          <StatCard label="Reward Points" value="1,200" color="#6f42c1" icon="🎁" />
          <StatCard label="Active Loans" value="0" color="#28a745" icon="📑" />
          <StatCard label="Alerts" value="1" color="#ffc107" icon="🔔" />
        </div>
      ) : role === "Executive" ? (
        <div style={statsGrid}>
          <StatCard label="My Total Apps"     value="24"     color="#003366" icon="🏦" />
          <StatCard label="Today's Apps"      value="3"      color="#17a2b8" icon="📅" />
          <StatCard label="Yesterday Apps"    value="2"      color="#6f42c1" icon="📆" />
          <StatCard label="KYC Completed"     value="20"     color="#28a745" icon="✅" />
          <StatCard label="KYC Pending"       value="4"      color="#ffc107" icon="⏳" />
        </div>
      ) : (
        <div style={statsGrid}>
          <StatCard label="Total Accounts"     value={d.totalAccounts}     color="#003366" icon="🏦" />
          <StatCard label="Today's Accounts"   value={d.todayAccounts}     color="#17a2b8" icon="📅" />
          <StatCard label="Yesterday Accounts" value={d.yesterdayAccounts} color="#6f42c1" icon="📆" />
          <StatCard label="KYC Completed"      value={d.kycCompleted}      color="#28a745" icon="✅" />
          <StatCard label="KYC Pending"        value={d.kycPending}        color="#ffc107" icon="⏳" />
        </div>
      )}

      {}
      {role !== "Customer" && (
        <div style={chartsRow}>
          {}
          <div style={chartCard}>
            <h4 style={chartTitle}>Accounts per Day (Last 7 Days)</h4>
            <ResponsiveContainer width="100%" height={220}>
              <BarChart data={d.chartData || []}>
                <XAxis dataKey="date" tick={{ fontSize: 12 }} />
                <YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
                <Tooltip />
                <Bar dataKey="accounts" fill="#003366" radius={[4,4,0,0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>

          {}
          <div style={chartCard}>
            <h4 style={chartTitle}>KYC Status</h4>
            <ResponsiveContainer width="100%" height={220}>
              <PieChart>
                <Pie
                  data={kycPieData}
                  cx="50%"
                  cy="50%"
                  outerRadius={80}
                  dataKey="value"
                  label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                >
                  {kycPieData.map((_, i) => (
                    <Cell key={i} fill={PIE_COLORS[i]} />
                  ))}
                </Pie>
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}

      {}
      {role !== "Customer" && (
        <div style={tableCard}>
          <h4 style={chartTitle}>📋 Verification Status</h4>
          <table style={table}>
            <thead>
              <tr style={tableHead}>
                <th style={th}>App ID</th>
                <th style={th}>KYC Status</th>
                <th style={th}>OCR Status</th>
                <th style={th}>Fraud Check</th>
                <th style={th}>AML Status</th>
                <th style={th}>Overall Status</th>
              </tr>
            </thead>
            <tbody>
              {d.recentApplications && d.recentApplications.length > 0 ? (
                d.recentApplications.map((app, i) => (
                  <tr key={`verify-${i}`} style={i % 2 === 0 ? tableRowEven : tableRowOdd}>
                    <td style={td}><strong>{app.appId}</strong></td>
                    <td style={td}><span style={statusBadge(app.kyc_status || 'pending')}>{app.kyc_status || 'Pending'}</span></td>
                    <td style={td}><span style={statusBadge(app.ocr_status || 'pending')}>{app.ocr_status || 'Pending'}</span></td>
                    <td style={td}><span style={statusBadge(app.fraud_level || 'pending')}>{app.fraud_level || 'Pending'}</span></td>
                    <td style={td}><span style={statusBadge(app.aml_status || 'pending')}>{app.aml_status || 'Pending'}</span></td>
                    <td style={td}><span style={statusBadge(app.status)}>{app.status}</span></td>
                  </tr>
                ))
              ) : (
                <tr><td colSpan="6" style={{...td, textAlign: 'center'}}>No applications to verify</td></tr>
              )}
            </tbody>
          </table>
        </div>
      )}

      {}
      {role === "Customer" ? (
        <div style={tableCard}>
          <h4 style={chartTitle}>Recent Transactions</h4>
          <table style={table}>
            <thead>
              <tr style={tableHead}>
                <th style={th}>Date</th>
                <th style={th}>Description</th>
                <th style={th}>Amount</th>
                <th style={th}>Status</th>
              </tr>
            </thead>
            <tbody>
              <tr style={tableRowEven}><td style={td}>May 01</td><td style={td}>Amazon.in</td><td style={td}>₹ 1,200</td><td style={td}><span style={statusBadge("Approved")}>Success</span></td></tr>
              <tr style={tableRowOdd}><td style={td}>Apr 29</td><td style={td}>Zomato</td><td style={td}>₹ 450</td><td style={td}><span style={statusBadge("Approved")}>Success</span></td></tr>
            </tbody>
          </table>
        </div>
      ) : (
      
        <div style={tableCard}>
          <h4 style={chartTitle}>Recent Applications</h4>
          {d.recentApplications && d.recentApplications.length > 0 ? (
            <table style={table}>
              <thead>
                <tr style={tableHead}>
                  <th style={th}>App ID</th>
                  <th style={th}>Type</th>
                  <th style={th}>Status</th>
                  <th style={th}>Date</th>
                </tr>
              </thead>
              <tbody>
                {d.recentApplications.map((app, i) => (
                  <tr key={i} style={i % 2 === 0 ? tableRowEven : tableRowOdd}>
                    <td style={td}>{app.appId}</td>
                    <td style={td}>{typeof app.type === 'object' ? (app.type?.product || app.type?.type || 'Unknown') : app.type}</td>
                    <td style={td}>
                      <span style={statusBadge(app.status)}>{app.status}</span>
                    </td>
                    <td style={td}>{app.createdAt}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <p style={emptyText}>No recent applications found.</p>
          )}
        </div>
      )}

    </div>
  );
}


const StatCard = ({ label, value, color, icon }) => (
  <div style={{ ...statCard, borderTop: `4px solid ${color}` }}>
    <div style={statIcon}>{icon}</div>
    <div style={{ ...statValue, color }}>{value ?? "-"}</div>
    <div style={statLabel}>{label}</div>
  </div>
);


const statusBadge = (status) => ({
  padding: "3px 10px",
  borderRadius: "12px",
  fontSize: "12px",
  fontWeight: "600",
  background: status === "Approved" ? "#d4edda" : status === "Rejected" ? "#f8d7da" : "#fff3cd",
  color: status === "Approved" ? "#155724" : status === "Rejected" ? "#721c24" : "#856404"
});


const container    = { padding: "28px", background: "#f4f6fa", minHeight: "100vh" };
const header       = { display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "24px" };
const welcomeText  = { color: "#003366", marginBottom: "2px" };
const roleText     = { color: "#666", fontSize: "13px" };
const newAppBtn    = { padding: "11px 22px", background: "#003366", color: "#fff", border: "none", borderRadius: "8px", cursor: "pointer", fontSize: "14px" };
const errorBanner  = { background: "#fff3cd", border: "1px solid #ffc107", color: "#856404", padding: "10px 16px", borderRadius: "6px", marginBottom: "16px", fontSize: "13px" };
const statsGrid    = { display: "grid", gridTemplateColumns: "repeat(5, 1fr)", gap: "16px", marginBottom: "24px" };
const statCard     = { background: "#fff", padding: "20px 16px", borderRadius: "10px", boxShadow: "0 2px 8px rgba(0,0,0,0.07)", textAlign: "center" };
const statIcon     = { fontSize: "24px", marginBottom: "8px" };
const statValue    = { fontSize: "28px", fontWeight: "700", marginBottom: "4px" };
const statLabel    = { fontSize: "12px", color: "#666" };
const chartsRow    = { display: "grid", gridTemplateColumns: "1fr 1fr", gap: "20px", marginBottom: "24px" };
const chartCard    = { background: "#fff", padding: "20px", borderRadius: "10px", boxShadow: "0 2px 8px rgba(0,0,0,0.07)" };
const chartTitle   = { color: "#003366", marginBottom: "16px", fontSize: "15px" };
const tableCard    = { background: "#fff", padding: "20px", borderRadius: "10px", boxShadow: "0 2px 8px rgba(0,0,0,0.07)" };
const table        = { width: "100%", borderCollapse: "collapse" };
const tableHead    = { background: "#003366" };
const th           = { padding: "10px 14px", color: "#fff", fontSize: "13px", textAlign: "left" };
const td           = { padding: "10px 14px", fontSize: "13px", color: "#333" };
const tableRowEven = { background: "#fff" };
const tableRowOdd  = { background: "#f8f9fa" };
const emptyText    = { color: "#888", fontSize: "14px", textAlign: "center", padding: "20px" };
const loadingStyle = { display: "flex", justifyContent: "center", alignItems: "center", height: "100vh", fontSize: "16px", color: "#003366" };

export default Dashboard;
