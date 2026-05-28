// API SERVICE
import axios from "axios";

// const BASE_URL = process.env.REACT_APP_API_URL || "http://localhost:5000/api";
const BASE_URL = process.env.REACT_APP_API_URL || "https://core-banking-system-1biy.onrender.com/api";

async function handleResponse(response) {
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.message || data.error || "Something went wrong");
  }
  return data;
}

export async function authLogin({ email, password }) {
  const response = await fetch(`${BASE_URL}/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  return handleResponse(response);
}

export async function authRegister({ email, password, first_name, last_name, role }) {
  const response = await fetch(`${BASE_URL}/auth/register`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password, first_name, last_name, role }),
  });
  return handleResponse(response);
}

// export async function submitApplication(applicants, accountType) {
//   console.log(BASE_URL)
//   console.log(applicants,accountType)
//   const response = await fetch(`${BASE_URL}/api/customer`, {
//     method: "POST",
//     headers: { "Content-Type": "application/json" },
//     body: JSON.stringify({ applicants, accountType, submittedAt: new Date() }),
//   });
//   return handleResponse(response);
// }


export async function submitApplication(applicants, accountType) {
  try {
    console.log(BASE_URL);
    console.log(applicants, accountType);

    const payload = {
      ...applicants,
      accountType,
      submittedAt: new Date(),
    };

    console.log(payload);

    const response = await axios.post(
      BASE_URL.endsWith("/api") ? `${BASE_URL}/customer` : `${BASE_URL}/api/customer`,
      payload,
      {
        headers: {
          "Content-Type": "application/json",
        },
      }
    );

    return response.data;
  } catch (error) {
    console.error("Error submitting application:", error);

    if (error.response) {
      throw error.response.data;
    } else if (error.request) {
      throw new Error("No response from server");
    } else {
      throw new Error(error.message);
    }
  }
}

export async function submitServiceRequest(requestData) {
  const response = await fetch(`${BASE_URL}/service-requests`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ ...requestData, status: "Pending" }),
  });
  return handleResponse(response);
}

export async function getDashboardStats(role) {
  const response = await fetch(`${BASE_URL}/dashboard/stats?role=${role}`);
  return handleResponse(response);
}

export async function startChatSession() {
  const response = await fetch(`${BASE_URL}/chat/session`, {
    method: "POST",
  });
  return handleResponse(response);
}

export async function sendChatMessage(sessionId, message) {
  const response = await fetch(`${BASE_URL}/chat/message`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ session_id: sessionId, message }),
  });
  return handleResponse(response);
}

export async function getUserProfile() {
  const token = localStorage.getItem("token");
  const response = await fetch(`${BASE_URL}/auth/profile`, {
    headers: { "Authorization": `Bearer ${token}` },
  });
  return handleResponse(response);
}

// KYC and Verification APIs
export async function verifyKYC(applicationId) {
  const token = localStorage.getItem("token");
  const response = await fetch(`${BASE_URL}/kyc/verify`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "Authorization": `Bearer ${token}`,
    },
    body: JSON.stringify({ application_id: applicationId }),
  });
  return handleResponse(response);
}

export async function getKYCStatus(applicationId) {
  const token = localStorage.getItem("token");
  const response = await fetch(`${BASE_URL}/kyc/status/${applicationId}`, {
    headers: { "Authorization": `Bearer ${token}` },
  });
  return handleResponse(response);
}

export async function verifyFraud(applicationId) {
  const token = localStorage.getItem("token");
  const response = await fetch(`${BASE_URL}/kyc/fraud/${applicationId}`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "Authorization": `Bearer ${token}`,
    },
  });
  return handleResponse(response);
}

export async function verifyAML(applicationId) {
  const token = localStorage.getItem("token");
  const response = await fetch(`${BASE_URL}/kyc/aml/${applicationId}`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "Authorization": `Bearer ${token}`,
    },
  });
  return handleResponse(response);
}

export async function getApplicationDetails(applicationId) {
  const token = localStorage.getItem("token");
  const response = await fetch(`${BASE_URL}/applications/${applicationId}`, {
    headers: { "Authorization": `Bearer ${token}` },
  });
  return handleResponse(response);
}

export async function openCbsAccount(applicationId, nominee, initialDeposit, welcomeServices) {
  const token = localStorage.getItem("token");
  const response = await fetch(`${BASE_URL}/applications/${applicationId}/cbs/open`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "Authorization": `Bearer ${token}`,
    },
    body: JSON.stringify({ nominee, initial_deposit: initialDeposit, welcome_services: welcomeServices }),
  });
  return handleResponse(response);
}

export async function fundCbsAccount(applicationId, amount) {
  const token = localStorage.getItem("token");
  const response = await fetch(`${BASE_URL}/applications/${applicationId}/cbs/fund`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "Authorization": `Bearer ${token}`,
    },
    body: JSON.stringify({ amount }),
  });
  return handleResponse(response);
}

export async function triggerCbsFulfillment(applicationId, services) {
  const token = localStorage.getItem("token");
  const response = await fetch(`${BASE_URL}/applications/${applicationId}/cbs/fulfillment`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "Authorization": `Bearer ${token}`,
    },
    body: JSON.stringify({ services }),
  });
  return handleResponse(response);
}

export async function getCbsStatus(applicationId) {
  const token = localStorage.getItem("token");
  const response = await fetch(`${BASE_URL}/applications/${applicationId}/cbs/status`, {
    headers: { "Authorization": `Bearer ${token}` },
  });
  return handleResponse(response);
}

export async function uploadDocument(applicationId, documentType, file) {
  const token = localStorage.getItem("token");
  const formData = new FormData();
  formData.append("application_id", applicationId);
  formData.append("document_type", documentType);
  formData.append("file", file);
  
  const response = await fetch(`${BASE_URL}/documents/upload`, {
    method: "POST",
    headers: { "Authorization": `Bearer ${token}` },
    body: formData,
  });
  return handleResponse(response);
}

// ==================== Chatbot Question Flow APIs ====================

/**
 * Get the initial account opening question
 * @param {string} sessionId - Session ID from startChatSession
 * @returns {Promise} Initial question object with text, type, and options
 */
export async function getInitialQuestion(sessionId) {
  const response = await fetch(`${BASE_URL}/chat/questions/initial?session_id=${sessionId}`);
  return handleResponse(response);
}

/**
 * Get next question based on current answer
 * @param {string} sessionId - Session ID
 * @param {string} answer - User's answer to the current question
 * @returns {Promise} Next question object or completion message
 */
export async function getNextQuestion(sessionId, answer) {
  const response = await fetch(`${BASE_URL}/chat/questions/next`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ session_id: sessionId, answer }),
  });
  return handleResponse(response);
}

/**
 * Get all account opening questions
 * @returns {Promise} Array of all questions for reference
 */
export async function getAllChatbotQuestions() {
  const response = await fetch(`${BASE_URL}/chat/questions/all`);
  return handleResponse(response);
}

/**
 * Get questions for a specific stage (0-8)
 * @param {number} stageNumber - Stage number (0=greeting, 1=branch_product, 2=features, etc.)
 * @returns {Promise} Array of questions for that stage
 */
export async function getQuestionsForStage(stageNumber) {
  const response = await fetch(`${BASE_URL}/chat/questions/stage/${stageNumber}`);
  return handleResponse(response);
}

/**
 * Get current session progress
 * @param {string} sessionId - Session ID
 * @returns {Promise} Progress object with current question, stage, and percentage
 */
export async function getSessionProgress(sessionId) {
  const response = await fetch(`${BASE_URL}/chat/progress?session_id=${sessionId}`);
  return handleResponse(response);
}

/**
 * Reset a session to start over
 * @param {string} sessionId - Session ID to reset
 * @returns {Promise} Confirmation message
 */
export async function resetChatSession(sessionId) {
  const response = await fetch(`${BASE_URL}/chat/reset`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ session_id: sessionId }),
  });
  return handleResponse(response);
}
