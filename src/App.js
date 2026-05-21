import React, { useState, useEffect } from "react";
import AccountType    from "./components/AccountType";
import AccountForm    from "./components/AccountForm";
import DocumentUpload from "./components/DocumentUpload";
import ReviewSubmit   from "./components/ReviewSubmit";
import StatusPage     from "./components/StatusPage";
import Nominee        from "./components/Nominee";
import LoanForm       from "./components/LoanForm";
import DepositCheck   from "./components/DepositCheck";
import Dashboard      from "./components/Dashboard";
import ServiceRequestForm from "./components/ServiceRequestForm";
import { submitServiceRequest, authLogin, authRegister, startChatSession, sendChatMessage } from "./services/api";






import {
  FaUser,
  FaWpforms,
  FaFileUpload,
  FaCheck,
  FaHome,
  FaTachometerAlt,
  FaUniversity,
  FaExchangeAlt,
  FaFolderOpen,
  FaSignOutAlt,
  FaComments,
} from "react-icons/fa";


const STEPS = [
  { name: "Account Type", icon: <FaUser /> },
  { name: "Form",         icon: <FaWpforms /> },
  { name: "Documents",    icon: <FaFileUpload /> },
  { name: "Nominee",      icon: <FaUser /> },
  { name: "Review",       icon: <FaCheck /> },
  { name: "Done",         icon: <FaHome /> },
];

const DEFAULT_CHAT_SUGGESTIONS = [
  "Enter your full name exactly as it appears on your Aadhaar or PAN card.",
  "What is your date of birth?",
  "Please select your gender.",
  "What is your marital status?",
  "Are you an Indian citizen or NRI?",
  "Enter your mobile number linked with Aadhaar.",
  "Please provide your active email address for banking alerts and statements.",
  "Would you like to enable WhatsApp banking notifications?",
  "Please enter your current residential address.",
  "Is your communication address different from your permanent address?",
  "Would you like to auto-fetch your address using Aadhaar verification?",
  "Please upload your PAN card image.",
  "Now upload the front side of your Aadhaar card.",
  "Would you like to complete e-KYC using OTP verification?",
  "Do you currently hold accounts in other banks?",
  "Which type of account would you like to open?",
  "Would you like to receive a debit card?",
  "Do you want international transactions enabled?",
  "Would you like to activate internet banking and mobile banking?",
  "Would you like to set transaction limits now?",
  "Would you like to add a nominee to your account?",
  "Would you like to make an initial deposit now?",
  "Choose your preferred payment method: UPI, Debit Card, or Net Banking.",
  "Would you like assistance choosing the best account type for your needs?"
];

const getNavItems = (role) => {
  if (!role) return [];
  switch (role) {
    case "Admin":
      return [
        { page: "dashboard",    icon: <FaTachometerAlt />, label: "Analytics Dashboard" },
        { page: "manageUsers",  icon: <FaUser />,          label: "Manage Users" },
        { page: "accounts",     icon: <FaUniversity />,    label: "All Branches Data" },
        { page: "activityLogs", icon: <FaFolderOpen />,    label: "Activity Logs" },
        { page: "settings",     icon: <FaExchangeAlt />,   label: "System Settings" },
      ];
    case "Manager":
      return [
        { page: "dashboard",       icon: <FaTachometerAlt />, label: "Branch Dashboard" },
        { page: "branchEmployees", icon: <FaUser />,          label: "Branch Employees" },
        { page: "kycApprovals",    icon: <FaCheck />,         label: "KYC Approvals" },
        { page: "accounts",        icon: <FaUniversity />,    label: "Branch Accounts" },
      ];
    case "Executive":
      return [
        { page: "dashboard",   icon: <FaTachometerAlt />, label: "Executive Dashboard" },
        { page: "newAccount",  icon: <FaUser />,          label: "Account Opening" },
        { page: "documents",   icon: <FaFileUpload />,    label: "Upload KYC" },
        { page: "myCustomers", icon: <FaUniversity />,    label: "My Customers" },
      ];
    case "Customer":
      return [
        { page: "dashboard",    icon: <FaTachometerAlt />, label: "Account Balance" },
        { page: "transactions", icon: <FaExchangeAlt />,   label: "Transaction History" },
        { page: "statements",   icon: <FaFolderOpen />,    label: "Download Statements" },
        { page: "services",     icon: <FaWpforms />,       label: "Apply for Services" },
      ];
    default:
      return [];
  }
};


function App() {


  const [page, setPage]                 = useState("dashboard");
  const [step, setStep]                 = useState(1);
  const [applicants, setApplicants]     = useState([{}]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [accountType, setAccountType]   = useState(null);
  const [appId, setAppId]               = useState("");


  const [isLoggedIn, setIsLoggedIn]       = useState(!!localStorage.getItem("role"));
  const [role, setRole]                   = useState(localStorage.getItem("role") || "");
  const [name, setName]                   = useState(localStorage.getItem("name") || "");
  const [showAuthModal, setShowAuthModal] = useState(false);
  const [authMode, setAuthMode]           = useState("login"); 
  const [serviceStatus, setServiceStatus] = useState(null); 
  const [activeService, setActiveService] = useState(null); 
  const [inputName, setInputName]         = useState("");
  const [inputId, setInputId]             = useState("");
  const [inputPassword, setInputPassword] = useState("");
  const [inputRole, setInputRole]         = useState("Customer");
  const [authError, setAuthError]         = useState("");

  const navItems = getNavItems(role);

  useEffect(() => {
    
    const publicPages = ["dashboard", "newAccount"];
    if (!isLoggedIn && !publicPages.includes(page)) {
      setPage("dashboard");
      return;
    }

    
    
    const wizardPages = ["newAccount"];
    if (isLoggedIn && !publicPages.includes(page) && !wizardPages.includes(page)) {
      const isAllowed = navItems.some(item => item.page === page);
      if (!isAllowed) {
        setPage("dashboard"); 
      }
    }
  }, [page, isLoggedIn, role, navItems]);

  
  const next = () => {
    setStep((s) => s + 1);
  };

  const prev = () => setStep((s) => Math.max(1, s - 1));

  const resetApp = () => {
    setStep(1);
    setApplicants([{}]);
    setCurrentIndex(0);
    setAccountType(null);
    setAppId("");
  };

  const handlePageChange = (p) => {
    if (p === "newAccount") resetApp();
    setPage(p);
  };

  
  const openAuthModal = (mode) => {
    setAuthMode(mode);
    setInputName("");
    setInputId("");
    setInputPassword("");
    setAuthError("");
    setShowAuthModal(true);
  };

  const handleAuthSubmit = async (e) => {
    e.preventDefault();
    setAuthError("");

    if (!inputId.trim()) {
      return setAuthError("Please enter your Email / User ID.");
    }
    if (!inputPassword) {
      return setAuthError("Please enter your password.");
    }

    if (authMode === "signup") {
      if (!/^[a-zA-Z\s]{3,}$/.test(inputName)) {
        return setAuthError("Name must be at least 3 letters long and contain no numbers/symbols.");
      }
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(inputId)) {
        return setAuthError("Please enter a valid email address.");
      }
      if (!/^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,}$/.test(inputPassword)) {
        return setAuthError("Password must be 8+ chars with uppercase, lowercase, number, and special character.");
      }
    }

    try {
      const userInput = inputId.trim().toLowerCase();
      let data;

      if (authMode === "signup") {
        const [first_name, ...rest] = inputName.trim().split(" ");
        const last_name = rest.join(" ");
        data = await authRegister({
          email: userInput,
          password: inputPassword,
          first_name,
          last_name,
          role: inputRole,
        });
      } else {
        data = await authLogin({
          email: userInput,
          password: inputPassword,
        });
      }

      const returnedName = data.user?.first_name
        ? `${data.user.first_name} ${data.user.last_name || ""}`.trim()
        : data.user?.email || inputId;
      const returnedRole = data.user?.role || inputRole;

      setName(returnedName);
      setRole(returnedRole);
      setIsLoggedIn(true);
      localStorage.setItem("token", data.token);
      localStorage.setItem("role", returnedRole);
      localStorage.setItem("name", returnedName);
      setShowAuthModal(false);
      setPage("dashboard");
    } catch (error) {
      setAuthError(error.message || "Failed to authenticate. Please try again.");
    }
  };

  const handleLogout = () => {
    setIsLoggedIn(false);
    setRole("");
    setName("");
    localStorage.removeItem("token");
    localStorage.removeItem("role");
    localStorage.removeItem("name");
    setPage("dashboard");
    resetApp();
  };

  
  const renderStepContent = () => {
    switch (step) {

      case 1:
        return (
          <AccountType setAccountType={setAccountType} next={next} />
        );

      case 2:
        if (accountType?.product === "Loan") {
          return (
            <LoanForm
              applicants={applicants}
              setApplicants={setApplicants}
              currentIndex={currentIndex}
              next={next}
            />
          );
        }
        if (accountType?.product === "TD" || accountType?.product === "RD") {
          return (
            <DepositCheck
              applicants={applicants}
              setApplicants={setApplicants}
              accountType={accountType}
              currentIndex={currentIndex}
              next={next}
            />
          );
        }
        return (
          <AccountForm
            accountType={accountType}
            applicants={applicants}
            setApplicants={setApplicants}
            currentIndex={currentIndex}
            setCurrentIndex={setCurrentIndex}
            next={next}
          />
        );

      case 3:
        return (
          <DocumentUpload
            applicants={applicants}
            setApplicants={setApplicants}
            currentIndex={currentIndex}
            next={next}
          />
        );

      case 4:
        return (
          <Nominee
            data={applicants}
            setApplicants={setApplicants}
            currentIndex={currentIndex}
            next={next}
          />
        );

      case 5:
        return (
          <ReviewSubmit
            applicants={applicants}
            accountType={accountType}
            next={next}
            setAppId={setAppId}
          />
        );

      case 6:
        return (
          <StatusPage
            appId={appId}
            applicants={applicants}
            accountType={accountType}
            resetApp={resetApp}
          />
        );

      default:
        return null;
    }
  };

  
  return (
    <div style={styles.layout}>

      {}
      <aside style={styles.sidebar}>

        {}
        <div style={styles.brand}>
          <div style={styles.brandIcon}>NB</div>
          <div>
            <div style={styles.brandName}>Nexus Bank</div>
            <div style={styles.brandSub}>Banking Portal</div>
          </div>
        </div>

        <div style={styles.divider} />

        {}
        <nav style={styles.nav}>
          <div style={styles.navLabel}>MAIN MENU</div>
          {navItems.map((item) => (
              <SidebarItem
                key={item.page}
                icon={item.icon}
                text={item.label}
                active={page === item.page}
                onClick={() => handlePageChange(item.page)}
              />
            ))}
        </nav>

        {}
        <div style={styles.sideBottom}>
          {isLoggedIn && (
            <>
              <div style={styles.userCard}>
                <div style={styles.userAvatar}>
                  {name.charAt(0).toUpperCase()}
                </div>
                <div style={{ flex: 1, minWidth: 0 }}>
                  <div style={styles.userName}>{name}</div>
                  <div style={styles.userRole}>{role}</div>
                </div>
              </div>
              <button style={styles.logoutBtn} onClick={handleLogout}>
                <FaSignOutAlt style={{ marginRight: "8px" }} />
                Logout
              </button>
            </>
          )}
        </div>

      </aside>

      {}
      <div style={styles.main}>

        {}
        <header style={styles.topbar}>
          <div style={styles.topbarLeft}>
            <span style={styles.pageTitle}>
              {navItems.find((n) => n.page === page)?.label ?? "Portal"}
            </span>
            {page === "newAccount" && step <= STEPS.length && (
              <span style={styles.stepBadge}>
                Step {step} of {STEPS.length} — {STEPS[step - 1]?.name}
              </span>
            )}
          </div>
          <div style={styles.topbarRight}>
            <input placeholder="Search..." style={styles.search} />
            <div style={styles.topbarTime}>
              {new Date().toLocaleDateString("en-IN", {
                weekday: "short", day: "numeric", month: "short",
              })}
            </div>
            {}
            {!isLoggedIn ? (
              <div style={{ display: "flex", gap: "8px" }}>
                <button style={styles.loginBtn} onClick={() => openAuthModal("login")}>Login</button>
                <button style={styles.signupBtn} onClick={() => openAuthModal("signup")}>Sign Up</button>
              </div>
            ) : (
              <div style={roleBadgeStyle(role)}>{role}</div>
            )}
          </div>
        </header>

        {}
        <main style={styles.content}>

          {}
          {page === "dashboard" && (
            isLoggedIn ? (
              <Dashboard onNavigate={handlePageChange} />
            ) : (
              <LandingPage onApply={() => handlePageChange("newAccount")} />
            )
          )}

          {}
          {page === "manageUsers" && (
            <MockTableModule
              title="Manage Users"
              icon="👥"
              headers={["Name", "Employee ID", "Role", "Branch", "Status"]}
              rows={[
                ["Ramesh Kumar", "EMP001", "Admin", "Head Office", "Active"],
                ["Sita Verma", "EMP045", "Manager", "Pune Main", "Active"],
                ["John Doe", "EMP089", "Executive", "Mumbai North", "On Leave"],
                ["Anita Singh", "EMP102", "Executive", "Delhi West", "Active"],
              ]}
            />
          )}

          {page === "accounts" && (
            <MockTableModule
              title={role === "Admin" ? "All Branches Data" : "Branch Accounts"}
              icon="🏢"
              headers={["Branch Name", "Total Accounts", "Deposit Volume", "Loan Volume", "Growth"]}
              rows={[
                ["Mumbai Central", "4,250", "₹ 18.5 Cr", "₹ 12.2 Cr", "+12%"],
                ["Pune City", "3,120", "₹ 12.1 Cr", "₹ 8.5 Cr", "+8%"],
                ["Delhi North", "2,840", "₹ 9.4 Cr", "₹ 6.1 Cr", "+5%"],
                ["Bangalore East", "3,900", "₹ 15.2 Cr", "₹ 10.4 Cr", "+15%"],
              ]}
            />
          )}

          {page === "kycApprovals" && (
            <MockTableModule
              title="Pending KYC Approvals"
              icon="⚖️"
              headers={["Applicant Name", "App ID", "Type", "Submission Date", "Action"]}
              rows={[
                ["Amit Shah", "APP-2024-001", "Savings", "2024-05-01", "REVIEW"],
                ["Priya Das", "APP-2024-002", "Loan", "2024-05-02", "REVIEW"],
                ["Rahul Jain", "APP-2024-003", "Current", "2024-05-03", "REVIEW"],
              ]}
              isApproval
            />
          )}

          {page === "transactions" && (
            <MockTableModule
              title="Transaction History"
              icon="↔️"
              headers={["Date", "Transaction Details", "Type", "Amount", "Balance"]}
              rows={[
                ["2024-05-03", "UPI-Amazon-Payment", "Debit", "₹ 1,250", "₹ 44,230"],
                ["2024-05-01", "Interest Credit", "Credit", "₹ 245", "₹ 45,480"],
                ["2024-04-28", "Cash Deposit - Self", "Credit", "₹ 10,000", "₹ 45,235"],
                ["2024-04-25", "ATM Withdrawal", "Debit", "₹ 2,000", "₹ 35,235"],
              ]}
            />
          )}

          {page === "activityLogs" && (
            <MockTableModule
              title="System Activity Logs"
              icon="📜"
              headers={["Timestamp", "User", "Action", "IP Address", "Severity"]}
              rows={[
                ["2024-05-04 01:12", "admin_shrut", "User Created: EMP105", "192.168.1.10", "Low"],
                ["2024-05-04 00:45", "manager_pune", "KYC Approved: APP-992", "172.16.0.42", "Medium"],
                ["2024-05-03 23:30", "SYSTEM", "Automated Backup Success", "Internal", "Info"],
                ["2024-05-03 22:15", "admin_shrut", "Modified Interest Rates", "192.168.1.10", "High"],
              ]}
            />
          )}

          {page === "settings" && (
            <div style={{ background: "#fff", padding: "28px", borderRadius: "12px", border: "1px solid #e5e7eb", marginTop: "20px" }}>
              <div style={{ display: "flex", alignItems: "center", gap: "12px", marginBottom: "24px" }}>
                <span style={{ fontSize: "24px" }}>⚙️</span>
                <h2 style={{ fontSize: "20px", color: "#0a2540", margin: 0 }}>System Settings</h2>
              </div>
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "30px" }}>
                <div>
                  <h4 style={{ fontSize: "14px", color: "#666", marginBottom: "15px" }}>General Configurations</h4>
                  {[
                    { label: "Maintenance Mode", desc: "Disable public access to forms", checked: false },
                    { label: "Auto-KYC Verification", desc: "Use AI to verify documents", checked: true },
                    { label: "Multi-Factor Auth", desc: "Require OTP for all logins", checked: true },
                  ].map(s => (
                    <div key={s.label} style={{ display: "flex", justifyContent: "space-between", marginBottom: "15px", padding: "10px", background: "#f9fafb", borderRadius: "6px" }}>
                      <div>
                        <div style={{ fontSize: "14px", fontWeight: 600 }}>{s.label}</div>
                        <div style={{ fontSize: "11px", color: "#9ca3af" }}>{s.desc}</div>
                      </div>
                      <input type="checkbox" checked={s.checked} readOnly />
                    </div>
                  ))}
                </div>
                <div>
                  <h4 style={{ fontSize: "14px", color: "#666", marginBottom: "15px" }}>Interest Rates (%)</h4>
                  {[
                    { label: "Savings Account", value: "3.5" },
                    { label: "Fixed Deposit", value: "7.2" },
                    { label: "Personal Loan", value: "11.5" },
                  ].map(r => (
                    <div key={r.label} style={{ marginBottom: "15px" }}>
                      <label style={{ display: "block", fontSize: "12px", marginBottom: "5px" }}>{r.label}</label>
                      <input style={{ width: "100%", padding: "8px", border: "1px solid #d1d5db", borderRadius: "4px" }} value={r.value} readOnly />
                    </div>
                  ))}
                  <button style={{ width: "100%", padding: "10px", background: "#0a2540", color: "#fff", border: "none", borderRadius: "6px", cursor: "pointer", marginTop: "10px" }}>Save Settings</button>
                </div>
              </div>
            </div>
          )}

          {page === "myCustomers" && (
            <MockTableModule
              title="My Assigned Customers"
              icon="👤"
              headers={["Customer Name", "Account No.", "Type", "Join Date", "KYC Status"]}
              rows={[
                ["Vikram Malhotra", "9988001122", "Savings", "2024-04-10", "Verified"],
                ["Sonal Gupta", "9988001145", "Current", "2024-04-15", "Pending"],
                ["Karan Oberoi", "9988001167", "Savings", "2024-04-22", "Verified"],
                ["Meera Nair", "9988001190", "Loan", "2024-05-01", "In Progress"],
              ]}
            />
          )}

          {page === "documents" && (
            <div style={{ background: "#fff", padding: "28px", borderRadius: "12px", border: "1px solid #e5e7eb", marginTop: "20px", textAlign: "center" }}>
              <div style={{ display: "flex", alignItems: "center", gap: "12px", marginBottom: "24px", textAlign: "left" }}>
                <span style={{ fontSize: "24px" }}>📁</span>
                <h2 style={{ fontSize: "20px", color: "#0a2540", margin: 0 }}>Document Repository</h2>
              </div>
              <div style={{ border: "2px dashed #d1d5db", padding: "40px", borderRadius: "8px", background: "#f9fafb", cursor: "pointer" }}>
                <div style={{ fontSize: "40px", marginBottom: "10px" }}>☁️</div>
                <h3 style={{ fontSize: "16px", marginBottom: "5px" }}>Click or Drag to Upload KYC</h3>
                <p style={{ fontSize: "12px", color: "#6b7280" }}>Supports PDF, JPG, PNG (Max 5MB)</p>
              </div>
              <div style={{ marginTop: "30px", textAlign: "left" }}>
                <h4 style={{ fontSize: "14px", marginBottom: "15px" }}>Recently Uploaded</h4>
                {[
                  { name: "aadhaar_card_v1.pdf", size: "1.2 MB", date: "Today" },
                  { name: "pan_card_front.jpg", size: "850 KB", date: "Yesterday" },
                ].map(f => (
                  <div key={f.name} style={{ display: "flex", justifyContent: "space-between", padding: "12px", borderBottom: "1px solid #f3f4f6" }}>
                    <div style={{ fontSize: "13px" }}>📄 {f.name}</div>
                    <div style={{ fontSize: "11px", color: "#9ca3af" }}>{f.size} | {f.date}</div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {page === "statements" && (
            <div style={{ background: "#fff", padding: "28px", borderRadius: "12px", border: "1px solid #e5e7eb", marginTop: "20px" }}>
              <div style={{ display: "flex", alignItems: "center", gap: "12px", marginBottom: "24px" }}>
                <span style={{ fontSize: "24px" }}>📄</span>
                <h2 style={{ fontSize: "20px", color: "#0a2540", margin: 0 }}>E-Statements</h2>
              </div>
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "16px" }}>
                {["April 2024", "March 2024", "February 2024", "January 2024", "December 2023", "November 2023"].map(m => (
                  <div key={m} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "16px", border: "1px solid #f3f4f6", borderRadius: "8px" }}>
                    <span style={{ fontSize: "14px", fontWeight: 500 }}>{m} Statement</span>
                    <button style={{ padding: "6px 12px", background: "#e8f0fe", color: "#1a73e8", border: "none", borderRadius: "4px", fontSize: "12px", fontWeight: 600, cursor: "pointer" }}>Download PDF</button>
                  </div>
                ))}
              </div>
            </div>
          )}

          {page === "services" && (
            <div style={{ background: "#fff", padding: "28px", borderRadius: "12px", border: "1px solid #e5e7eb", marginTop: "20px" }}>
              <div style={{ display: "flex", alignItems: "center", gap: "12px", marginBottom: "24px" }}>
                <span style={{ fontSize: "24px" }}>🛠️</span>
                <h2 style={{ fontSize: "20px", color: "#0a2540", margin: 0 }}>Service Requests</h2>
              </div>
              <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: "20px" }}>
                {[
                  { title: "Checkbook Request", icon: "📖", desc: "Request a new 25-page checkbook" },
                  { title: "Debit Card Block", icon: "🚫", desc: "Instantly block your active card" },
                  { title: "Address Update", icon: "🏠", desc: "Request change of communication address" },
                  { title: "Govt. Schemes", icon: "🇮🇳", desc: "Apply for PMJDY, Sukanya Samriddhi, etc." },
                  { title: "Insurance Cover", icon: "🛡️", desc: "Apply for life or health insurance" },
                  { title: "Tax Certificates", icon: "🏦", desc: "Download Interest/Form 16A" },
                ].map(s => (
                  <div key={s.title} style={{ padding: "20px", border: "1px solid #f3f4f6", borderRadius: "10px", textAlign: "center", cursor: "pointer", transition: "transform 0.2s" }}>
                    <div style={{ fontSize: "30px", marginBottom: "12px" }}>{s.icon}</div>
                    <div style={{ fontSize: "14px", fontWeight: 600, color: "#0a2540", marginBottom: "6px" }}>{s.title}</div>
                    <div style={{ fontSize: "11px", color: "#9ca3af", marginBottom: "12px" }}>{s.desc}</div>
                    <button 
                      onClick={() => setActiveService(s)}
                      style={{ width: "100%", padding: "8px", background: "#0a2540", color: "#fff", border: "none", borderRadius: "6px", fontSize: "12px", cursor: "pointer" }}
                    >
                      Apply Now
                    </button>
                  </div>
                ))}
              </div>


              {activeService && (
                <ServiceRequestForm 
                  service={activeService}
                  onClose={() => setActiveService(null)}
                  onSubmit={(data) => {
                    submitServiceRequest(data)
                      .then(() => {
                        setActiveService(null);
                        setServiceStatus({ name: data.service, date: new Date().toLocaleDateString() });
                      })
                      .catch(err => {
                        alert("Backend Error: " + err.message + ". (Proceeding for demo)");
                        setActiveService(null);
                        setServiceStatus({ name: data.service, date: new Date().toLocaleDateString() });
                      });
                  }}
                />
              )}


              {serviceStatus && (
                <div style={{ marginTop: "24px", padding: "16px", background: "#f0fdf4", border: "1px solid #bbf7d0", borderRadius: "8px", display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                  <div style={{ fontSize: "13px", color: "#166534" }}>
                    <strong>Request Sent:</strong> Your request for <b>{serviceStatus.name}</b> has been registered successfully on {serviceStatus.date}. 
                    Reference ID: <b>SR-{Math.floor(Math.random()*90000) + 10000}</b>
                  </div>
                  <button 
                    onClick={() => setServiceStatus(null)}
                    style={{ background: "none", border: "none", color: "#166534", fontWeight: 600, cursor: "pointer", fontSize: "12px" }}
                  >
                    Dismiss
                  </button>
                </div>
              )}
            </div>
          )}

          {page === "branchEmployees" && (
            <MockTableModule
              title="Branch Staff Directory"
              icon="🏢"
              headers={["Name", "Designation", "Shift", "Today Status", "Action"]}
              rows={[
                ["Rahul Khanna", "Sr. Executive", "General", "Present", "MESSAGE"],
                ["Sneha Patil", "Executive", "Morning", "On Leave", "MESSAGE"],
                ["Amol Deshmukh", "Cashier", "General", "Present", "MESSAGE"],
                ["Riya Sharma", "Executive", "Evening", "Present", "MESSAGE"],
              ]}
            />
          )}


          {page === "newAccount" && (
            <>

              {step < 6 && (
                <div style={styles.stepBar}>
                  {STEPS.map((s, index) => {
                    const n        = index + 1;
                    const isDone   = step > n;
                    const isActive = step === n;
                    return (
                      <React.Fragment key={index}>
                        <div style={styles.stepNode}>
                          <div
                            style={{
                              ...styles.stepCircle,
                              background: isDone   ? "#1a6b3c"
                                        : isActive ? "#0a2540"
                                        :            "#e5e7eb",
                              color: isDone || isActive ? "#fff" : "#9ca3af",
                              
                            }}
                          >
                            {isDone ? "✓" : n}
                          </div>
                          <span
                            style={{
                              ...styles.stepLabel,
                              color:      isActive ? "#0a2540" : isDone ? "#1a6b3c" : "#9ca3af",
                              fontWeight: isActive ? 600 : 400,
                            }}
                          >
                            {s.name}
                          </span>
                        </div>
                        {index < STEPS.length - 1 && (
                          <div
                            style={{
                              ...styles.stepLine,
                              background: step > n ? "#1a6b3c" : "#e5e7eb",
                            }}
                          />
                        )}
                      </React.Fragment>
                    );
                  })}
                </div>
              )}


              <div style={styles.wizardContent}>
                {renderStepContent()}
              </div>


              {step > 1 && step < 6 && (
                <div style={styles.navRow}>
                  <button style={styles.backBtn} onClick={prev}>
                    ← Back
                  </button>
                </div>
              )}
            </>
          )}

        </main>
      </div>


      <AIChatWidget />

      {showAuthModal && (
        <div style={styles.modalOverlay}>
          <div style={styles.modalContent}>
            <h2 style={styles.modalTitle}>{authMode === "login" ? "Login" : "Sign Up"}</h2>
            <form onSubmit={handleAuthSubmit} style={styles.modalForm}>
              {authError && <div style={{ color: "#dc2626", fontSize: "12px", background: "#fee2e2", padding: "8px", borderRadius: "6px" }}>{authError}</div>}
              {authMode === "signup" && (
                <div style={styles.modalField}>
                  <label style={styles.modalLabel}>Full Name</label>
                  <input style={styles.modalInput} value={inputName} onChange={e => setInputName(e.target.value)} placeholder="e.g. Shruti" />
                </div>
              )}
              <div style={styles.modalField}>
                <label style={styles.modalLabel}>Email / User ID</label>
                <input style={styles.modalInput} value={inputId} onChange={e => setInputId(e.target.value)} placeholder="name@example.com" />
              </div>
              <div style={styles.modalField}>
                <label style={styles.modalLabel}>Password</label>
                <input type="password" style={styles.modalInput} value={inputPassword} onChange={e => setInputPassword(e.target.value)} placeholder="••••••••" />
              </div>
              <div style={styles.modalField}>
                <label style={styles.modalLabel}>Select Role</label>
                <select style={styles.modalInput} value={inputRole} onChange={e => setInputRole(e.target.value)}>
                  <option value="Admin">Admin</option>
                  <option value="Manager">Manager</option>
                  <option value="Executive">Executive</option>
                  <option value="Customer">Customer</option>
                </select>
              </div>
              <div style={{ display: "flex", gap: "10px", marginTop: "10px" }}>
                <button type="button" onClick={() => setShowAuthModal(false)} style={styles.modalCancelBtn}>Cancel</button>
                <button type="submit" style={styles.modalSubmitBtn}>{authMode === "login" ? "Login" : "Create Account"}</button>
              </div>
            </form>
          </div>
        </div>
      )}

    </div>
  );
}


function AIChatWidget() {
  const [isChatOpen, setIsChatOpen]           = useState(false);
  const [chatSessionId, setChatSessionId]     = useState("");
  const [chatMessages, setChatMessages]       = useState([]);
  const [chatInput, setChatInput]             = useState("");
  const [chatLoading, setChatLoading]         = useState(false);
  const [chatError, setChatError]             = useState("");
  const [chatSuggestions, setChatSuggestions] = useState([]);

  const startChat = async () => {
    setIsChatOpen(true);
    setChatError("");

    if (chatSessionId) {
      return;
    }

    setChatLoading(true);
    try {
      const result = await startChatSession();
      setChatSessionId(result.session_id || result.sessionId || "");
      setChatMessages([
        {
          sender: "bot",
          text: result.message || "Hello! I am your AI assistant. How can I help you today?"
        }
      ]);
      setChatSuggestions(result.suggested_actions || DEFAULT_CHAT_SUGGESTIONS);
    } catch (error) {
      setChatError("Unable to start chat. Please try again.");
    } finally {
      setChatLoading(false);
    }
  };

  const toggleChat = () => {
    if (isChatOpen) {
      setIsChatOpen(false);
      return;
    }
    startChat();
  };

  const handleChatSend = async (event) => {
    event.preventDefault();
    const message = chatInput.trim();
    if (!message) return;

    setChatMessages((prev) => [...prev, { sender: "user", text: message }]);
    setChatInput("");
    setChatLoading(true);
    setChatError("");

    try {
      const result = await sendChatMessage(chatSessionId, message);
      const botText = result.bot_response || result.botResponse || result.message || "Sorry, I did not understand that. Please try again.";
      setChatMessages((prev) => [...prev, { sender: "bot", text: botText }]);
      setChatSuggestions(result.suggested_actions || DEFAULT_CHAT_SUGGESTIONS);
    } catch (error) {
      setChatError("Chat failed. Please try again.");
      setChatMessages((prev) => [...prev, { sender: "bot", text: "I couldn't send that message. Please try again." }]);
    } finally {
      setChatLoading(false);
    }
  };

  const handleQuickReply = async (suggestion) => {
    if (!suggestion) return;

    setChatMessages((prev) => [...prev, { sender: "user", text: suggestion }] );
    setChatInput("");
    setChatLoading(true);
    setChatError("");

    try {
      const result = await sendChatMessage(chatSessionId, suggestion);
      const botText = result.bot_response || result.botResponse || result.message || "Sorry, I did not understand that. Please try again.";
      setChatMessages((prev) => [...prev, { sender: "bot", text: botText }]);
      setChatSuggestions(result.suggested_actions || DEFAULT_CHAT_SUGGESTIONS);
    } catch (error) {
      setChatError("Chat failed. Please try again.");
      setChatMessages((prev) => [...prev, { sender: "bot", text: "I couldn't send that message. Please try again." }]);
    } finally {
      setChatLoading(false);
    }
  };

  return (
    <>
      <div style={styles.chatLauncher} onClick={toggleChat}>
        <FaComments />
        <span>AI Assistant</span>
      </div>

      {isChatOpen && (
        <div style={styles.chatWindow}>
          <div style={styles.chatHeader}>
            <span>AI Assistant</span>
            <button style={styles.chatCloseBtn} onClick={() => setIsChatOpen(false)}>×</button>
          </div>

          <div style={styles.chatBody}>
            {chatError && <div style={styles.chatError}>{chatError}</div>}
            {chatLoading && <div style={styles.chatStatus}>Typing...</div>}
            {chatMessages.length === 0 && !chatLoading && (
              <div style={styles.chatStatus}>Say hello to start the conversation.</div>
            )}
            {chatMessages.map((msg, index) => (
              <div
                key={index}
                style={msg.sender === "user" ? styles.chatMessageUser : styles.chatMessageBot}
              >
                <div style={msg.sender === "user" ? styles.chatBubbleUser : styles.chatBubbleBot}>
                  <span style={{ whiteSpace: 'pre-wrap' }}>{msg.text}</span>
                </div>
              </div>
            ))}

            {chatSuggestions.length > 0 && (
              <div style={styles.quickReplies}>
                {chatSuggestions.map((suggestion, index) => (
                  <button
                    key={index}
                    type="button"
                    style={styles.quickReplyButton}
                    onClick={() => handleQuickReply(suggestion)}
                  >
                    {suggestion}
                  </button>
                ))}
              </div>
            )}
          </div>

          <form style={styles.chatForm} onSubmit={handleChatSend}>
            <input
              value={chatInput}
              onChange={(e) => setChatInput(e.target.value)}
              placeholder="Type your question..."
              style={styles.chatInput}
            />
            <button type="submit" style={styles.chatSendBtn} disabled={chatLoading || !chatSessionId}>
              Send
            </button>
          </form>
        </div>
      )}
    </>
  );
}

function SidebarItem({ icon, text, onClick, active }) {
  return (
    <div
      onClick={onClick}
      style={{
        ...styles.sideItem,
        background: active ? "rgba(255,255,255,0.12)" : "transparent",
        color:      active ? "#ffffff"                 : "rgba(255,255,255,0.6)",
        borderLeft: active ? "3px solid #60a5fa"       : "3px solid transparent",
      }}
    >
      <span style={styles.sideIcon}>{icon}</span>
      <span>{text}</span>
    </div>
  );
}


function MockTableModule({ title, icon, headers, rows, isApproval }) {
  const [search, setSearch] = useState("");
  
  const filteredRows = rows.filter(row => 
    row.some(cell => cell.toString().toLowerCase().includes(search.toLowerCase()))
  );

  return (
    <div style={{ background: "#fff", padding: "28px", borderRadius: "12px", border: "1px solid #e5e7eb", marginTop: "20px", boxShadow: "0 1px 4px rgba(0,0,0,0.06)" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "24px" }}>
        <div style={{ display: "flex", alignItems: "center", gap: "12px" }}>
          <span style={{ fontSize: "24px" }}>{icon}</span>
          <h2 style={{ fontSize: "20px", color: "#0a2540", margin: 0 }}>{title}</h2>
        </div>
        <div style={{ position: "relative" }}>
          <input 
            placeholder="Search this module..." 
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            style={{ padding: "8px 12px", border: "1px solid #d1d5db", borderRadius: "6px", fontSize: "13px", width: "220px", outline: "none" }} 
          />
          <span style={{ position: "absolute", right: "10px", top: "8px", color: "#9ca3af" }}>🔍</span>
        </div>
      </div>
      <div style={{ overflowX: "auto" }}>
        <table style={{ width: "100%", borderCollapse: "collapse" }}>
          <thead>
            <tr style={{ background: "#f9fafb", borderBottom: "1px solid #e5e7eb" }}>
              {headers.map(h => (
                <th key={h} style={{ textAlign: "left", padding: "12px 16px", fontSize: "12px", fontWeight: 600, color: "#4b5563", textTransform: "uppercase" }}>{h}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {filteredRows.length > 0 ? filteredRows.map((row, i) => (
              <tr key={i} style={{ borderBottom: "1px solid #f3f4f6" }}>
                {row.map((cell, j) => (
                  <td key={j} style={{ padding: "14px 16px", fontSize: "14px", color: "#111827" }}>
                    {cell === "REVIEW" ? (
                      <button style={{ padding: "6px 12px", background: "#0a2540", color: "#fff", border: "none", borderRadius: "4px", fontSize: "11px", cursor: "pointer" }}>Verify KYC</button>
                    ) : cell === "Active" || cell === "Present" || cell === "Verified" ? (
                      <span style={{ color: "#16a34a", fontWeight: 600 }}>● {cell}</span>
                    ) : cell === "On Leave" || cell === "Pending" ? (
                      <span style={{ color: "#dc2626", fontWeight: 600 }}>● {cell}</span>
                    ) : cell}
                  </td>
                ))}
              </tr>
            )) : (
              <tr>
                <td colSpan={headers.length} style={{ textAlign: "center", padding: "40px", color: "#9ca3af", fontSize: "14px" }}>No matching results found for "{search}"</td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}

function LandingPage({ onApply }) {
  return (
    <div style={{ display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", minHeight: "60vh", textAlign: "center", padding: "40px 20px" }}>
      <h1 style={{ fontSize: "36px", color: "#0a2540", marginBottom: "16px", fontWeight: "800" }}>Welcome to Nexus Bank</h1>
      <p style={{ fontSize: "16px", color: "#4b5563", maxWidth: "600px", marginBottom: "32px", lineHeight: "1.6" }}>
        Experience the future of banking. Manage your accounts, apply for loans, and grow your wealth with our next-generation digital portal.
      </p>
      <div style={{ display: "flex", gap: "16px", flexWrap: "wrap", justifyContent: "center" }}>
        <button onClick={onApply} style={{ padding: "14px 28px", background: "#1a73e8", color: "#fff", border: "none", borderRadius: "8px", fontSize: "15px", fontWeight: "600", cursor: "pointer", boxShadow: "0 4px 12px rgba(26,115,232,0.3)" }}>
          Apply as Guest
        </button>
      </div>
      <div style={{ marginTop: "40px", padding: "20px", background: "#f0f9ff", border: "1px solid #bae6fd", borderRadius: "12px", maxWidth: "500px", color: "#0c4a6e", fontSize: "14px" }}>
        <strong>Note:</strong> Applying as a guest will initiate a standard application. You will be required to complete full KYC verification.
      </div>


    </div>
  );
}


const roleBadgeStyle = (role) => ({
  fontSize:     "11px",
  fontWeight:   "700",
  padding:      "3px 10px",
  borderRadius: "20px",
  background:
    role === "Admin"   ? "#fef08a" :
    role === "Manager" ? "#bae6fd" : "#bbf7d0",
  color:
    role === "Admin"   ? "#713f12" :
    role === "Manager" ? "#0c4a6e" : "#14532d",
});


const styles = {

  layout: {
    display:    "flex",
    minHeight:  "100vh",
    fontFamily: "'Segoe UI', system-ui, sans-serif",
    background: "#f3f4f6",
  },


  sidebar: {
    width:         "240px",
    background:    "#0a2540",
    display:       "flex",
    flexDirection: "column",
    flexShrink:    0,
    boxShadow:     "2px 0 8px rgba(0,0,0,0.15)",
  },

  brand: {
    display:    "flex",
    alignItems: "center",
    gap:        "12px",
    padding:    "20px 16px",
  },
  brandIcon: {
    width:          "36px",
    height:         "36px",
    background:     "linear-gradient(135deg, #1a73e8, #0d47a1)",
    borderRadius:   "8px",
    display:        "flex",
    alignItems:     "center",
    justifyContent: "center",
    color:          "#fff",
    fontWeight:     "900",
    fontSize:       "13px",
    flexShrink:     0,
  },
  brandName: {
    color:         "#fff",
    fontWeight:    700,
    fontSize:      "15px",
    letterSpacing: "0.3px",
  },
  brandSub: {
    color:    "rgba(255,255,255,0.4)",
    fontSize: "11px",
    marginTop: "1px",
  },

  divider: {
    height:     "1px",
    background: "rgba(255,255,255,0.08)",
    margin:     "0 16px",
  },

  nav: {
    flex:    1,
    padding: "12px 8px",
  },
  navLabel: {
    color:         "rgba(255,255,255,0.3)",
    fontSize:      "10px",
    fontWeight:    600,
    letterSpacing: "0.1em",
    padding:       "8px 10px 6px",
  },

  sideItem: {
    display:      "flex",
    alignItems:   "center",
    gap:          "10px",
    padding:      "10px 12px",
    borderRadius: "6px",
    cursor:       "pointer",
    fontSize:     "13px",
    fontWeight:   500,
    transition:   "all 0.15s",
    marginBottom: "2px",
  },
  sideIcon: { fontSize: "14px", flexShrink: 0 },

  sideBottom: {
    borderTop: "1px solid rgba(255,255,255,0.08)",
  },
  userCard: {
    display:    "flex",
    alignItems: "center",
    gap:        "10px",
    padding:    "14px 16px",
    background: "rgba(0,0,0,0.1)",
  },
  userAvatar: {
    width:          "34px",
    height:         "34px",
    background:     "linear-gradient(135deg, #1a73e8, #0d47a1)",
    borderRadius:   "50%",
    display:        "flex",
    alignItems:     "center",
    justifyContent: "center",
    color:          "#fff",
    fontWeight:     900,
    fontSize:       "15px",
    flexShrink:     0,
  },
  userName: {
    color:        "#fff",
    fontSize:     "13px",
    fontWeight:   600,
    overflow:     "hidden",
    textOverflow: "ellipsis",
    whiteSpace:   "nowrap",
  },
  userRole: {
    color:    "rgba(255,255,255,0.4)",
    fontSize: "11px",
  },
  logoutBtn: {
    display:        "flex",
    alignItems:     "center",
    justifyContent: "center",
    width:          "100%",
    padding:        "12px 16px",
    background:     "rgba(220,53,69,0.12)",
    border:         "none",
    borderTop:      "1px solid rgba(255,255,255,0.06)",
    color:          "rgba(255,120,120,0.85)",
    fontSize:       "13px",
    fontWeight:     600,
    cursor:         "pointer",
  },


  main: {
    flex:          1,
    display:       "flex",
    flexDirection: "column",
    minWidth:      0,
  },

  topbar: {
    background:     "#fff",
    borderBottom:   "1px solid #e5e7eb",
    padding:        "12px 24px",
    display:        "flex",
    justifyContent: "space-between",
    alignItems:     "center",
    gap:            "16px",
  },
  topbarLeft: { display: "flex", alignItems: "center", gap: "12px" },
  pageTitle:  { fontSize: "16px", fontWeight: 600, color: "#0a2540" },
  stepBadge: {
    fontSize:     "11px",
    background:   "#e8f0fe",
    color:        "#1a73e8",
    padding:      "3px 10px",
    borderRadius: "12px",
    fontWeight:   500,
  },
  topbarRight: { display: "flex", alignItems: "center", gap: "12px" },
  search: {
    padding:      "7px 12px",
    border:       "1px solid #e5e7eb",
    borderRadius: "6px",
    fontSize:     "13px",
    width:        "200px",
    outline:      "none",
    background:   "#f9fafb",
    color:        "#374151",
  },
  topbarTime: { fontSize: "12px", color: "#6b7280", whiteSpace: "nowrap" },

  content: {
    flex:      1,
    padding:   "24px",
    overflowY: "auto",
  },


  stepBar: {
    display:      "flex",
    alignItems:   "center",
    background:   "#fff",
    borderRadius: "10px",
    padding:      "16px 20px",
    marginBottom: "20px",
    boxShadow:    "0 1px 3px rgba(0,0,0,0.08)",
    border:       "1px solid #e5e7eb",
  },
  stepNode: {
    display:       "flex",
    flexDirection: "column",
    alignItems:    "center",
    gap:           "6px",
    minWidth:      "60px",
  },
  stepCircle: {
    width:          "28px",
    height:         "28px",
    borderRadius:   "50%",
    display:        "flex",
    alignItems:     "center",
    justifyContent: "center",
    fontSize:       "11px",
    fontWeight:     600,
    transition:     "all 0.25s",
  },
  stepLabel: {
    fontSize:   "10px",
    textAlign:  "center",
    transition: "color 0.25s",
    whiteSpace: "nowrap",
  },
  stepLine: {
    flex:         1,
    height:       "2px",
    borderRadius: "1px",
    margin:       "0 4px",
    marginBottom: "18px",
    transition:   "background 0.25s",
  },

  wizardContent: { marginBottom: "8px" },
  navRow:        { marginTop: "12px" },
  backBtn: {
    padding:      "9px 20px",
    background:   "transparent",
    border:       "1px solid #d1d5db",
    borderRadius: "6px",
    fontSize:     "13px",
    fontWeight:   500,
    color:        "#374151",
    cursor:       "pointer",
  },



  loginBtn: {
    padding: "6px 14px", background: "transparent", color: "#1a73e8", border: "1px solid #1a73e8", borderRadius: "6px", cursor: "pointer", fontSize: "13px", fontWeight: 600
  },
  signupBtn: {
    padding: "6px 14px", background: "#1a73e8", color: "#fff", border: "1px solid #1a73e8", borderRadius: "6px", cursor: "pointer", fontSize: "13px", fontWeight: 600
  },
  modalOverlay: {
    position: "fixed", top: 0, left: 0, width: "100%", height: "100%", background: "rgba(0,0,0,0.5)", display: "flex", alignItems: "center", justifyContent: "center", zIndex: 1000
  },
  modalContent: {
    background: "#fff", padding: "30px", borderRadius: "12px", width: "350px", boxShadow: "0 10px 25px rgba(0,0,0,0.2)"
  },
  modalTitle: { margin: "0 0 20px 0", fontSize: "20px", color: "#0a2540" },
  modalForm:  { display: "flex", flexDirection: "column", gap: "16px" },
  modalField: { display: "flex", flexDirection: "column", gap: "6px" },
  modalLabel: { fontSize: "12px", fontWeight: 600, color: "#4b5563" },
  modalInput: { padding: "10px", border: "1px solid #d1d5db", borderRadius: "6px", fontSize: "14px", outline: "none" },
  modalCancelBtn: { flex: 1, padding: "10px", background: "#f3f4f6", color: "#4b5563", border: "none", borderRadius: "6px", cursor: "pointer", fontWeight: 600 },
  modalSubmitBtn: { flex: 1, padding: "10px", background: "#1a73e8", color: "#fff", border: "none", borderRadius: "6px", cursor: "pointer", fontWeight: 600 },
  chatLauncher: {
    position: "fixed",
    bottom: "30px",
    right: "30px",
    zIndex: 1100,
    background: "#4f46e5",
    color: "#fff",
    padding: "12px 18px",
    borderRadius: "999px",
    display: "flex",
    alignItems: "center",
    gap: "10px",
    cursor: "pointer",
    boxShadow: "0 20px 40px rgba(79,70,229,0.24)",
    fontWeight: 700,
    fontSize: "14px",
  },
  chatWindow: {
    position: "fixed",
    bottom: "100px",
    right: "30px",
    zIndex: 1100,
    width: "360px",
    maxHeight: "560px",
    background: "#fff",
    border: "1px solid #e5e7eb",
    borderRadius: "18px",
    boxShadow: "0 20px 50px rgba(15,23,42,0.15)",
    display: "flex",
    flexDirection: "column",
    overflow: "hidden",
  },
  chatHeader: {
    padding: "14px 16px",
    background: "#4338ca",
    color: "#fff",
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    fontWeight: 700,
    fontSize: "14px",
  },
  chatCloseBtn: {
    background: "transparent",
    border: "none",
    color: "#fff",
    fontSize: "20px",
    cursor: "pointer",
    lineHeight: "1",
  },
  chatBody: {
    padding: "12px",
    flex: 1,
    overflowY: "auto",
    background: "#f8fafc",
  },
  chatMessageUser: {
    marginBottom: "12px",
    display: "flex",
    justifyContent: "flex-end",
  },
  chatMessageBot: {
    marginBottom: "12px",
    display: "flex",
    justifyContent: "flex-start",
  },
  chatBubbleUser: {
    maxWidth: "75%",
    padding: "10px 14px",
    background: "#2563eb",
    color: "#fff",
    borderRadius: "18px 18px 0 18px",
    fontSize: "13px",
    lineHeight: "1.4",
  },
  chatBubbleBot: {
    maxWidth: "75%",
    padding: "10px 14px",
    background: "#e5e7eb",
    color: "#111827",
    borderRadius: "18px 18px 18px 0",
    fontSize: "13px",
    lineHeight: "1.4",
  },
  chatForm: {
    display: "flex",
    gap: "10px",
    padding: "12px",
    borderTop: "1px solid #e5e7eb",
    background: "#fff",
  },
  chatInput: {
    flex: 1,
    padding: "10px 14px",
    border: "1px solid #d1d5db",
    borderRadius: "999px",
    outline: "none",
    fontSize: "14px",
  },
  chatSendBtn: {
    padding: "10px 16px",
    background: "#4338ca",
    color: "#fff",
    border: "none",
    borderRadius: "999px",
    cursor: "pointer",
    fontWeight: 700,
  },
  quickReplies: {
    display: "flex",
    flexWrap: "wrap",
    gap: "8px",
    margin: "12px 0",
    padding: "0 10px",
  },
  quickReplyButton: {
    background: "#eef2ff",
    border: "1px solid #c7d2fe",
    borderRadius: "999px",
    color: "#1d4ed8",
    padding: "8px 12px",
    cursor: "pointer",
    fontSize: "12px",
    whiteSpace: "nowrap",
  },
  chatError: {
    padding: "10px 12px",
    color: "#b91c1c",
    background: "#fee2e2",
    borderRadius: "10px",
    margin: "8px 0",
    fontSize: "13px",
  },
  chatStatus: {
    padding: "10px 12px",
    color: "#0f172a",
    background: "#f1f5f9",
    borderRadius: "10px",
    margin: "8px 0",
    fontSize: "13px",
  },
};



export default App;
