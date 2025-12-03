# Final Assignment — Comprehensive Documentation

## Table of Contents

1. [Installation](#installation)
2. [Running Instructions](#running-instructions)
3. [API Usage](#api-usage)
4. [User Guidance](#user-guidance)
5. [Troubleshooting](#troubleshooting)

---

## Installation

### Prerequisites

- **Node.js** (v14 or higher) and `npm` installed
- **Python** (v3.7 or higher) installed
- Optional: Virtual environment for Python

### Step 1: Install Root Dependencies

From the project root directory:

```powershell
npm install
```

This installs `concurrently` as a dev dependency, allowing you to run both backend and frontend with a single command.

### Step 2: Install Frontend Dependencies

From the project root:

```powershell
npm install --prefix frontend
```

Or navigate to the frontend folder and install:

```powershell
cd frontend
npm install
```

### Step 3: Set Up Python Backend (Optional but Recommended)

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If a `requirements.txt` file exists, install Python dependencies:

```powershell
pip install -r requirements.txt
```

---

## Running Instructions

### Option 1: Run Both Backend and Frontend Together (Recommended)

From the project root:

```powershell
npm run start
```

This command will:

- Start the Python backend on its configured port (typically `http://localhost:5000`)
- Start the Vite frontend development server (typically `http://localhost:5173`)
- Both processes run concurrently in the same terminal

### Option 2: Run Backend Only

From the project root:

```powershell
python app.py
```

Or if using a virtual environment (after activation):

```powershell
python app.py
```

### Option 3: Run Frontend Only

From the project root:

```powershell
npm --prefix frontend run dev
```

Or navigate to frontend and run:

```powershell
cd frontend
npm run dev
```

### Option 4: Run Without Installing Root Dependencies

If you prefer not to install `concurrently` at root level:

```powershell
npx concurrently "python app.py" "npm --prefix frontend run dev"
```

### Stopping the Application

Press `Ctrl+C` in the terminal to stop the running processes.

---

## API Usage

### Backend API Overview

The backend provides RESTful API endpoints for managing patient data, encounters, and analytics.

### Common API Endpoints

#### Authentication

- **Login**

  ```
  POST /api/login
  Content-Type: application/json

  {
    "username": "your_username",
    "password": "your_password"
  }
  ```

  Returns: Authentication token or session information

#### Patients Management

- **Get All Patients**

  ```
  GET /api/patients
  ```

  Returns: List of all patients

- **Get Single Patient**

  ```
  GET /api/patients/<patient_id>
  ```

  Returns: Patient details

- **Create New Patient**

  ```
  POST /api/patients
  Content-Type: application/json

  {
    "name": "John Doe",
    "age": 30,
    "email": "john@example.com",
    "phone": "1234567890"
  }
  ```

  Returns: Created patient object

- **Update Patient**

  ```
  PUT /api/patients/<patient_id>
  Content-Type: application/json

  {
    "name": "Updated Name",
    "age": 31
  }
  ```

  Returns: Updated patient object

- **Delete Patient**
  ```
  DELETE /api/patients/<patient_id>
  ```
  Returns: Success confirmation

#### Encounters Management

- **Get All Encounters**

  ```
  GET /api/encounters
  ```

  Returns: List of all encounters

- **Create Encounter**

  ```
  POST /api/encounters
  Content-Type: application/json

  {
    "patient_id": "123",
    "date": "2025-12-02",
    "description": "Follow-up visit",
    "notes": "Patient is doing well"
  }
  ```

  Returns: Created encounter object

#### Analytics

- **Get Analytics Data**

  ```
  GET /api/analytics
  ```

  Returns: Analytics summary (patient count, encounters, etc.)

- **Get Enhanced Analytics**
  ```
  GET /api/analytics/enhanced
  ```
  Returns: Detailed analytics with charts data

### Using the API with Frontend

The frontend automatically communicates with the backend via the API. All requests are handled through the `frontend/src/api.js` module.

Example in React component:

```javascript
import { getPatients, createPatient } from "./api";

// Fetch patients
const patients = await getPatients();

// Create new patient
const newPatient = await createPatient({
  name: "Jane Doe",
  age: 28,
  email: "jane@example.com",
});
```

---

## User Guidance

### Frontend Navigation

#### Login Page

1. Start the application using `npm run start`
2. Open browser to `http://localhost:5173`
3. Enter your credentials on the login page
4. Click "Login" to access the application

#### Patients Page

- **View All Patients**: Display of all patients with their details
- **Add Patient**: Click "Add Patient" button to create a new patient
- **Edit Patient**: Click on a patient row to view/edit details
- **Delete Patient**: Use the delete button to remove a patient

#### Encounters Page

- **View Encounters**: List of all patient encounters
- **Add Encounter**: Record a new encounter for a patient
- **Filter**: Filter encounters by patient or date range

#### Analytics Page

- **Dashboard**: View overall statistics (total patients, encounters, etc.)
- **Charts**: Interactive charts showing patient trends
- **Reports**: Generate and export analytics reports

### Best Practices

1. **Session Management**

   - Always log in before accessing patient data
   - Your session will timeout after a period of inactivity
   - Log out when finished to secure your account

2. **Data Entry**

   - Ensure all required fields are filled before submitting
   - Use consistent formats (dates, phone numbers, etc.)
   - Review data before confirming entry

3. **Performance**

   - The application loads faster after the first load
   - Clear browser cache if experiencing issues
   - Keep the browser window open during active use

4. **Security**
   - Never share your login credentials
   - Do not store sensitive data locally
   - Use HTTPS in production environments

---

## Troubleshooting

### Issue: 'concurrently' is not recognized

**Solution 1:** Install concurrently as a dev dependency

```powershell
npm install --save-dev concurrently
npm run start
```

**Solution 2:** Use npx to run without installation

```powershell
npx concurrently "python app.py" "npm --prefix frontend run dev"
```

### Issue: Port Already in Use

**Backend (Python):**

```powershell
# Find process using port 5000
netstat -ano | findstr :5000
# Kill the process (replace PID with actual process ID)
taskkill /PID <PID> /F
```

**Frontend (Node):**

```powershell
# Find process using port 5173
netstat -ano | findstr :5173
# Kill the process
taskkill /PID <PID> /F
```

### Issue: Module Not Found (Python)

**Solution:**

```powershell
# Activate virtual environment
.\.venv\Scripts\Activate.ps1
# Install requirements
pip install -r requirements.txt
# Run app
python app.py
```

### Issue: Frontend Not Loading

**Solutions:**

1. Check that the backend is running (should see logs in terminal)
2. Clear browser cache: `Ctrl+Shift+Delete`
3. Restart the frontend: `Ctrl+C` and rerun `npm --prefix frontend run dev`
4. Check browser console for errors: `F12` → Console tab

### Issue: API Requests Failing

**Solutions:**

1. Verify backend is running: Visit `http://localhost:5000` in browser
2. Check network tab in browser developer tools (`F12` → Network)
3. Verify API endpoint URLs in `frontend/src/api.js`
4. Check backend logs for error messages

### Issue: Port 5173 or 5000 Not Accessible

**Solution:** Verify the ports are not blocked by firewall

```powershell
# Check Windows Firewall
Get-NetFirewallRule | Where-Object { $_.DisplayName -like "*node*" -or $_.DisplayName -like "*python*" }
```

---
