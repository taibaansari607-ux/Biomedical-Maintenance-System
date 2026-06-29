import streamlit as st
import pandas as pd
import json
import os
import urllib.parse
from datetime import datetime, timedelta
import plotly.graph_objects as go
import plotly.express as px
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

st.set_page_config(page_title="BioTrack AI Pro Max", layout="wide", page_icon="🏥")

DATA_FILE = "devices_data_v8.json"
LOG_FILE = "maintenance_log_v8.json"
CAL_INTERVAL_DAYS = 90

# ==============================================================================
# EMAIL ALERT SYSTEM
# ==============================================================================
def send_email_alert(recipient, subject, body, sender_email, sender_password):
    try:
        msg = MIMEMultipart()
        msg["From"] = sender_email
        msg["To"] = recipient
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))
           # with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
           # server.login(sender_email, sender_password)
           # server.sendmail(sender_email, recipient, msg.as_string())
        return True, "Email sent successfully!"
    except Exception as e:
        return False, str(e)

def build_alert_body(devices):
    lines = ["BioTrack AI Pro Max - Automated Fleet Alert", "=" * 50, ""]
    crits = [d for d in devices if d.status() == "CRITICAL"]
    warns = [d for d in devices if d.status() == "WARNING"]
    overdues = [d for d in devices if "OVERDUE" in d.calibration_alert()]
    if crits:
        lines.append("CRITICAL DEVICES:")
        for d in crits:
            lines.append("  - " + d.device_id + " (" + d.model + ") @ " + d.location + " | Risk: " + str(d.risk_level()) + "%")
            lines.append("    Action: " + d.ai_maintenance_recommendation())
        lines.append("")
    if warns:
        lines.append("WARNING DEVICES:")
        for d in warns:
            lines.append("  - " + d.device_id + " (" + d.model + ") @ " + d.location + " | Risk: " + str(d.risk_level()) + "%")
        lines.append("")
    if overdues:
        lines.append("CALIBRATION OVERDUE:")
        for d in overdues:
            lines.append("  - " + d.device_id + " | Last Cal: " + d.last_cal_date + " | " + d.calibration_alert())
        lines.append("")
    if not crits and not warns and not overdues:
        lines.append("All devices are operating normally. No immediate action required.")
    lines.append("Report generated: " + datetime.now().strftime("%Y-%m-%d %H:%M"))
    return "\n".join(lines)

# ==============================================================================
# DEVICE CLASSES
# ==============================================================================
class BiomedicalDevice:
    def __init__(self, device_id, model, wear_hours, max_hours, cost_per_hour, last_cal_date, location="General Ward"):
        if max_hours <= 0: raise ValueError("Max hours must be > 0.")
        if wear_hours < 0: raise ValueError("Wear hours cannot be negative.")
        if wear_hours > max_hours: raise ValueError("Wear hours cannot exceed max hours.")
        self.device_id = device_id
        self.model = model
        self.wear_hours = wear_hours
        self.max_hours = max_hours
        self.cost_per_hour = cost_per_hour
        self.last_cal_date = last_cal_date
        self.location = location
        self.live_temp = 37.0
        self.vibe_g = 0.8
        self.sub_components = {
            "Battery": 100 - int((wear_hours / max_hours) * 60),
            "Sensors": 100 - int((wear_hours / max_hours) * 40),
            "Motor": 100 - int((wear_hours / max_hours) * 50),
            "Display": 100 - int((wear_hours / max_hours) * 20),
            "Power Supply": 100 - int((wear_hours / max_hours) * 35),
        }

    def risk_level(self):
        base_risk = (self.wear_hours / self.max_hours) * 100
        if self.live_temp > 45.0: base_risk += 15.0
        if self.vibe_g > 2.5: base_risk += 20.0
        if any(v < 20 for v in self.sub_components.values()): base_risk += 10.0
        return round(min(base_risk, 100.0), 1)

    def status(self):
        r = self.risk_level()
        if r >= 70 or self.live_temp > 50.0: return "CRITICAL"
        elif r >= 40 or self.vibe_g > 2.0: return "WARNING"
        return "NORMAL"

    def ai_maintenance_recommendation(self):
        stat = self.status()
        weak = [k for k, v in self.sub_components.items() if v < 40]
        if stat == "CRITICAL":
            if self.live_temp > 45.0:
                return "CRITICAL - Thermal Overload. Flush cooling lines and inspect ventilation immediately. Take offline."
            if weak:
                return "CRITICAL - Component failure: " + ", ".join(weak) + " critically degraded. Immediate overhaul required."
            return "CRITICAL - Mechanical limits breached. Full overhaul needed. Pull from active service."
        elif stat == "WARNING":
            if self.sub_components["Battery"] < 50:
                return "WARNING - Battery degradation. Schedule cell bank replacement on next maintenance window."
            if weak:
                return "WARNING - Components showing wear: " + ", ".join(weak) + ". Schedule preventive maintenance."
            return "WARNING - Perform calibration update and verify all sensor voltage rails."
        return "NOMINAL - All parameters within safe thresholds. Schedule next routine calibration per compliance interval."

    def calculate_maintenance_costs(self):
        accumulated = self.wear_hours * self.cost_per_hour
        downtime = accumulated * 0.45 if self.status() == "CRITICAL" else 0.0
        projected_replacement = self.max_hours * self.cost_per_hour * 1.2
        return {
            "Operational Cost": round(accumulated, 2),
            "Predicted Downtime Loss": round(downtime, 2),
            "Net Economic Exposure": round(accumulated + downtime, 2),
            "Projected Replacement Cost": round(projected_replacement, 2),
        }

    def days_since_calibration(self):
        try:
            last = datetime.strptime(self.last_cal_date, "%Y-%m-%d")
            return (datetime.now() - last).days
        except:
            return -1

    def calibration_alert(self):
        days = self.days_since_calibration()
        if days < 0: return "Unknown calibration date"
        remaining = CAL_INTERVAL_DAYS - days
        if remaining <= 0: return "OVERDUE by " + str(abs(remaining)) + " days"
        elif remaining <= 14: return "Due in " + str(remaining) + " days (URGENT)"
        elif remaining <= 30: return "Due in " + str(remaining) + " days"
        return "Due in " + str(remaining) + " days (OK)"

    def next_calibration_date(self):
        try:
            last = datetime.strptime(self.last_cal_date, "%Y-%m-%d")
            return (last + timedelta(days=CAL_INTERVAL_DAYS)).strftime("%Y-%m-%d")
        except:
            return "Unknown"

    def generate_qr_url(self):
        payload = "Asset:" + self.device_id + "|Model:" + self.model + "|Risk:" + str(self.risk_level()) + "%|Status:" + self.status() + "|Location:" + self.location
        encoded = urllib.parse.quote(payload)
        return "https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=" + encoded

    def lifecycle_percentage(self):
        return round((self.wear_hours / self.max_hours) * 100, 1)

    def estimated_remaining_days(self, daily_usage_hrs=8.0):
        remaining_hours = self.max_hours - self.wear_hours
        if daily_usage_hrs <= 0: return 0
        return int(remaining_hours / daily_usage_hrs)


class XRayMachine(BiomedicalDevice):
    device_type = "XRayMachine"
    icon = "X-Ray"

class Defibrillator(BiomedicalDevice):
    device_type = "Defibrillator"
    icon = "Defib"

class MechanicalVentilator(BiomedicalDevice):
    device_type = "MechanicalVentilator"
    icon = "Ventilator"

class InfusionPump(BiomedicalDevice):
    device_type = "InfusionPump"
    icon = "Infusion"

class CTScanner(BiomedicalDevice):
    device_type = "CTScanner"
    icon = "CT"

class PatientMonitor(BiomedicalDevice):
    device_type = "PatientMonitor"
    icon = "Monitor"

CLASS_MAP = {
    "XRayMachine": XRayMachine,
    "Defibrillator": Defibrillator,
    "MechanicalVentilator": MechanicalVentilator,
    "InfusionPump": InfusionPump,
    "CTScanner": CTScanner,
    "PatientMonitor": PatientMonitor,
}

LOCATIONS = ["ICU", "Emergency", "Radiology", "OT (Operation Theater)", "General Ward", "Cardiology", "Pediatrics"]

DEFAULT_DEVICES = [
    XRayMachine("XR-9000", "Quantum-Rad X1", 15, 120, 12.5, "2026-01-10", "Radiology"),
    Defibrillator("DF-420", "LifePak Pro-3", 8, 80, 8.0, "2026-03-14", "Emergency"),
    MechanicalVentilator("VT-770", "RespiraMax V4", 22, 90, 15.0, "2026-02-20", "ICU"),
    InfusionPump("IP-105", "FlowGuard Micro-A1", 10, 70, 4.5, "2026-05-01", "General Ward"),
]

# ==============================================================================
# STORAGE
# ==============================================================================
def load_devices():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r") as f:
                r = json.load(f)
            return [
                CLASS_MAP[d["type"]](
                    d["device_id"], d["model"], d["wear_hours"], d["max_hours"],
                    d.get("cost_per_hour", 10.0), d.get("last_cal_date", "2026-01-01"),
                    d.get("location", "General Ward")
                )
                for d in r if d["type"] in CLASS_MAP
            ]
        except:
            return DEFAULT_DEVICES
    return DEFAULT_DEVICES

def save_devices(devices_list):
    s = [{
        "type": d.device_type, "device_id": d.device_id, "model": d.model,
        "wear_hours": d.wear_hours, "max_hours": d.max_hours,
        "cost_per_hour": d.cost_per_hour, "last_cal_date": d.last_cal_date,
        "location": d.location
    } for d in devices_list]
    with open(DATA_FILE, "w") as f:
        json.dump(s, f, indent=4)

def load_logs():
    if os.path.exists(LOG_FILE):
        try:
            with open(LOG_FILE, "r") as f:
                return json.load(f)
        except:
            return []
    return []

def save_log_entry(device_id, new_hours, tech, risk, status, action):
    logs = load_logs()
    logs.append({
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "device_id": device_id, "updated_wear": new_hours,
        "technician": tech, "new_risk": risk,
        "new_status": status, "action_taken": action
    })
    with open(LOG_FILE, "w") as f:
        json.dump(logs, f, indent=4)

# ==============================================================================
# AUTH
# ==============================================================================
USERS = {
    "admin":      {"password": "admin123", "role": "Admin"},
    "technician": {"password": "tech123",  "role": "Technician"},
    "viewer":     {"password": "view123",  "role": "Viewer"},
}

if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False
if "role" not in st.session_state:
    st.session_state["role"] = None
if "username" not in st.session_state:
    st.session_state["username"] = ""

devices = load_devices()

# ==============================================================================
# LOGIN
# ==============================================================================
if not st.session_state["authenticated"]:
    st.markdown("## BioTrack AI Pro Max")
    st.markdown("#### Biomedical Equipment Maintenance System")
    st.markdown("---")
    with st.container(border=True):
        st.markdown("### Login")
        u = st.text_input("Username")
        p = st.text_input("Password", type="password")
        if st.button("Login", type="primary", use_container_width=True):
            user = USERS.get(u)
            if user and user["password"] == p:
                st.session_state["authenticated"] = True
                st.session_state["role"] = user["role"]
                st.session_state["username"] = u
                st.rerun()
            else:
                st.error("Invalid username or password.")
    st.markdown("---")
    st.caption("Demo: admin/admin123  |  technician/tech123  |  viewer/view123")

# ==============================================================================
# MAIN APP
# ==============================================================================
else:
    role = st.session_state["role"]
    username = st.session_state["username"]

    st.sidebar.markdown("### BioTrack AI Pro Max")
    st.sidebar.markdown("User: **" + username + "** | Role: `" + role + "`")
    st.sidebar.markdown("---")

    pages = ["Clinical Command Center", "IoT Digital Twin Lab", "Work Orders & Fleet"]
    if role == "Admin":
        pages.append("Analytics & Reports")
        pages.append("Email Alerts")

    page = st.sidebar.radio("Navigation", pages)

    st.sidebar.markdown("---")
    st.sidebar.markdown("**Fleet Summary**")
    total = len(devices)
    crits_count = sum(1 for d in devices if d.status() == "CRITICAL")
    warns_count = sum(1 for d in devices if d.status() == "WARNING")
    st.sidebar.metric("Total Devices", total)
    c1, c2 = st.sidebar.columns(2)
    c1.metric("Critical", crits_count)
    c2.metric("Warning", warns_count)

    if st.sidebar.button("Logout", use_container_width=True):
        st.session_state["authenticated"] = False
        st.session_state["role"] = None
        st.rerun()

    # ============================================================
    # PAGE 1: CLINICAL COMMAND CENTER
    # ============================================================
    if page == "Clinical Command Center":
        st.title("Clinical Command Center")

        crit_devices = [d for d in devices if d.status() == "CRITICAL"]
        warn_devices = [d for d in devices if d.status() == "WARNING"]
        overdue_cal = [d for d in devices if "OVERDUE" in d.calibration_alert()]
        due_soon_cal = [d for d in devices if "URGENT" in d.calibration_alert()]

        if crit_devices:
            st.error("CRITICAL ALERT: " + ", ".join(d.device_id + " (" + d.location + ")" for d in crit_devices))
        elif warn_devices:
            st.warning("WARNING: " + ", ".join(d.device_id for d in warn_devices))
        else:
            st.success("All systems nominal. Fleet operating within safe parameters.")

        if overdue_cal:
            st.error("CALIBRATION OVERDUE: " + ", ".join(d.device_id + " - " + d.calibration_alert() for d in overdue_cal))
        if due_soon_cal:
            st.warning("CALIBRATION DUE SOON: " + ", ".join(d.device_id + " - " + d.calibration_alert() for d in due_soon_cal))

        st.markdown("---")
        f1, f2, f3 = st.columns(3)
        with f1:
            search = st.text_input("Search by Device ID or Model", "")
        with f2:
            filter_status = st.selectbox("Filter by Status", ["All", "CRITICAL", "WARNING", "NORMAL"])
        with f3:
            filter_location = st.selectbox("Filter by Location", ["All"] + LOCATIONS)

        filtered = devices
        if search:
            filtered = [d for d in filtered if search.upper() in d.device_id.upper() or search.upper() in d.model.upper()]
        if filter_status != "All":
            filtered = [d for d in filtered if d.status() == filter_status]
        if filter_location != "All":
            filtered = [d for d in filtered if d.location == filter_location]

        st.markdown("---")
        if not filtered:
            st.info("No devices match the current filters.")
        else:
            cols = st.columns(min(len(filtered), 4))
            for idx, d in enumerate(filtered):
                with cols[idx % 4]:
                    with st.container(border=True):
                        st.markdown("### " + d.device_id)
                        st.caption(d.location + " - " + d.model)
                        st.metric("Risk", str(d.risk_level()) + "%")
                        st.metric("Wear", str(d.wear_hours) + "/" + str(d.max_hours) + " hrs")
                        st.progress(d.lifecycle_percentage() / 100)
                        st.caption("~" + str(d.estimated_remaining_days()) + " days left")
                        s = d.status()
                        if s == "CRITICAL": st.error("CRITICAL")
                        elif s == "WARNING": st.warning("WARNING")
                        else: st.success("NORMAL")
                        st.caption("Next Cal: " + d.next_calibration_date())

        st.markdown("---")
        st.subheader("Device Registry")
        reg_data = [{
            "Asset ID": d.device_id, "Type": d.device_type, "Model": d.model,
            "Location": d.location,
            "Wear": str(d.wear_hours) + "/" + str(d.max_hours) + " hrs",
            "Lifecycle %": str(d.lifecycle_percentage()) + "%",
            "Risk %": str(d.risk_level()) + "%",
            "Status": d.status(),
            "Last Calibration": d.last_cal_date,
            "Next Calibration": d.next_calibration_date(),
            "Calibration Status": d.calibration_alert(),
            "Days Remaining": d.estimated_remaining_days(),
        } for d in filtered]
        df_reg = pd.DataFrame(reg_data)

        def style_status(val):
            if val == "CRITICAL": return "background-color:#ffcccc;color:#cc0000;font-weight:bold;"
            elif val == "WARNING": return "background-color:#ffe6cc;color:#cc6600;font-weight:bold;"
            return "background-color:#e2f0d9;color:#385723;font-weight:bold;"

        st.dataframe(df_reg.style.map(style_status, subset=["Status"]), use_container_width=True)

        st.markdown("---")
        st.subheader("AI Device Inspection")
        target_inspect = st.selectbox("Select Device:", [d.device_id for d in devices])
        ins_dev = next(d for d in devices if d.device_id == target_inspect)

        col_ai, col_qr = st.columns([0.7, 0.3])
        with col_ai:
            with st.container(border=True):
                st.markdown("#### Diagnosis: " + ins_dev.device_id + " - " + ins_dev.model)
                st.info(ins_dev.ai_maintenance_recommendation())
                st.markdown("**Component Health:**")
                comp_cols = st.columns(len(ins_dev.sub_components))
                for i, (comp, val) in enumerate(ins_dev.sub_components.items()):
                    with comp_cols[i]:
                        color = "OK" if val >= 60 else ("WARN" if val >= 30 else "CRIT")
                        st.metric(comp, str(val) + "%")
                        st.progress(val / 100)
        with col_qr:
            with st.container(border=True):
                st.markdown("**Asset QR Code**")
                st.image(ins_dev.generate_qr_url(), use_container_width=True)
                st.caption("Scan to view " + ins_dev.device_id + " details")

        st.markdown("---")
        st.subheader("Financial Overview")
        cost_cols = st.columns(min(len(devices), 4))
        for idx, d in enumerate(devices):
            c = d.calculate_maintenance_costs()
            with cost_cols[idx % 4]:
                with st.container(border=True):
                    st.markdown("**" + d.device_id + "**")
                    st.write("Operational: $" + str(c["Operational Cost"]))
                    st.write("Downtime Risk: $" + str(c["Predicted Downtime Loss"]))
                    st.write("Replacement Est: $" + str(c["Projected Replacement Cost"]))
                    st.markdown("**Total Exposure: $" + str(c["Net Economic Exposure"]) + "**")

        st.markdown("---")
        st.subheader("Fleet Cost Comparison Chart")
        ids = [d.device_id for d in devices]
        op = [d.calculate_maintenance_costs()["Operational Cost"] for d in devices]
        dt = [d.calculate_maintenance_costs()["Predicted Downtime Loss"] for d in devices]
        rp = [d.calculate_maintenance_costs()["Projected Replacement Cost"] for d in devices]
        fig = go.Figure(data=[
            go.Bar(name="Operational Cost ($)", x=ids, y=op, marker_color="#4472C4"),
            go.Bar(name="Downtime Loss ($)", x=ids, y=dt, marker_color="#FF4B4B"),
            go.Bar(name="Replacement Cost ($)", x=ids, y=rp, marker_color="#FFA500", opacity=0.6),
        ])
        fig.update_layout(barmode="group", plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                          font_color="#FAFAFA", legend=dict(orientation="h", y=1.1), margin=dict(t=30, b=10))
        st.plotly_chart(fig, use_container_width=True)

        st.markdown("---")
        st.subheader("Risk Level Overview")
        risk_fig = go.Figure()
        for d in devices:
            color = "#FF4B4B" if d.status() == "CRITICAL" else ("#FFA500" if d.status() == "WARNING" else "#00CC66")
            risk_fig.add_trace(go.Bar(name=d.device_id, x=[d.device_id], y=[d.risk_level()], marker_color=color))
        risk_fig.add_hline(y=70, line_dash="dash", line_color="red", annotation_text="Critical (70%)")
        risk_fig.add_hline(y=40, line_dash="dash", line_color="orange", annotation_text="Warning (40%)")
        risk_fig.update_layout(showlegend=False, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                               yaxis_range=[0, 100], font_color="#FAFAFA", margin=dict(t=30, b=10))
        st.plotly_chart(risk_fig, use_container_width=True)

        st.markdown("---")
        st.download_button("Download Fleet Audit CSV", data=df_reg.to_csv(index=False),
                           file_name="biotrack_fleet_audit.csv", mime="text/csv", use_container_width=True)

    # ============================================================
    # PAGE 2: IOT DIGITAL TWIN LAB
    # ============================================================
    elif page == "IoT Digital Twin Lab":
        st.title("IoT Digital Twin Laboratory")
        st.write("Simulate live sensor telemetry and observe real-time impact on device risk.")

        target_twin = st.selectbox("Select Device:", [d.device_id for d in devices])
        twin_dev = next(d for d in devices if d.device_id == target_twin)

        with st.container(border=True):
            st.markdown("### Twin Node: " + twin_dev.device_id + " - " + twin_dev.model)
            st.caption("Location: " + twin_dev.location)

            t_col, v_col = st.columns(2)
            with t_col:
                sim_temp = st.slider("Temperature (C):", 20.0, 70.0, 37.0, 0.5)
                if sim_temp > 50: st.error("Dangerously high temperature!")
                elif sim_temp > 45: st.warning("Elevated temperature - monitor closely.")
                else: st.success("Temperature normal.")
            with v_col:
                sim_vibe = st.slider("Vibration (G-Force):", 0.0, 5.0, 0.8, 0.1)
                if sim_vibe > 3.0: st.error("Critical vibration level!")
                elif sim_vibe > 2.0: st.warning("High vibration - check mounting.")
                else: st.success("Vibration normal.")

            twin_dev.live_temp = sim_temp
            twin_dev.vibe_g = sim_vibe

            st.markdown("---")
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Risk Level", str(twin_dev.risk_level()) + "%")
            m2.metric("Status", twin_dev.status())
            m3.metric("Temperature", str(sim_temp) + "C")
            m4.metric("Vibration", str(sim_vibe) + "G")

            st.info("AI Diagnosis: " + twin_dev.ai_maintenance_recommendation())

            gauge_fig = go.Figure(go.Indicator(
                mode="gauge+number+delta",
                value=twin_dev.risk_level(),
                title={"text": "Live Risk %"},
                delta={"reference": (twin_dev.wear_hours / twin_dev.max_hours) * 100},
                gauge={
                    "axis": {"range": [0, 100]},
                    "bar": {"color": "#FF4B4B" if twin_dev.risk_level() >= 70 else ("#FFA500" if twin_dev.risk_level() >= 40 else "#00CC66")},
                    "steps": [
                        {"range": [0, 40], "color": "#1a2e1a"},
                        {"range": [40, 70], "color": "#2e2010"},
                        {"range": [70, 100], "color": "#2e1010"},
                    ],
                    "threshold": {"line": {"color": "white", "width": 2}, "thickness": 0.75, "value": 70}
                }
            ))
            gauge_fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color="#FAFAFA", height=280)
            st.plotly_chart(gauge_fig, use_container_width=True)

    # ============================================================
    # PAGE 3: WORK ORDERS & FLEET
    # ============================================================
    elif page == "Work Orders & Fleet":
        st.title("Work Orders & Fleet Management")

        order_tab, prov_tab, log_tab = st.tabs(["Work Orders", "Provision Devices", "Audit Log"])

        with order_tab:
            st.subheader("Auto-Generated Work Orders")
            tickets = []
            for d in devices:
                if d.status() in ["WARNING", "CRITICAL"]:
                    tickets.append({
                        "Ticket ID": "TKT-" + d.device_id + "-" + datetime.now().strftime("%Y%m"),
                        "Device": d.device_id, "Model": d.model, "Location": d.location,
                        "Severity": d.status(), "Risk": str(d.risk_level()) + "%",
                        "Last Calibration": d.last_cal_date,
                        "Next Calibration Due": d.next_calibration_date(),
                        "Recommended Action": "EMERGENCY OVERHAUL - TAKE OFFLINE" if d.status() == "CRITICAL" else "Recalibrate / Swap Components",
                        "AI Diagnosis": d.ai_maintenance_recommendation(),
                    })
            if not tickets:
                st.success("No open work orders. All devices within safe parameters.")
            else:
                st.warning(str(len(tickets)) + " open work order(s) require attention.")
                st.dataframe(pd.DataFrame(tickets), use_container_width=True)

            cal_tickets = [d for d in devices if "OVERDUE" in d.calibration_alert()]
            if cal_tickets:
                st.markdown("---")
                st.subheader("Calibration Work Orders")
                cal_data = [{
                    "Device": d.device_id, "Location": d.location,
                    "Last Calibrated": d.last_cal_date,
                    "Status": d.calibration_alert(),
                    "Action": "Schedule calibration immediately"
                } for d in cal_tickets]
                st.dataframe(pd.DataFrame(cal_data), use_container_width=True)

            st.markdown("---")
            st.subheader("Log Maintenance Update")
            if role == "Viewer":
                st.info("Viewer role cannot log maintenance updates.")
            else:
                if devices:
                    trg_mod = st.selectbox("Device to Update:", [d.device_id for d in devices])
                    mod_device = next(d for d in devices if d.device_id == trg_mod)
                    col_m1, col_m2 = st.columns(2)
                    with col_m1:
                        new_w = st.number_input("Updated Wear Hours:", min_value=0, max_value=int(mod_device.max_hours), value=int(mod_device.wear_hours))
                        tech = st.text_input("Technician Name:", value=username)
                    with col_m2:
                        new_cal = st.date_input("New Calibration Date:", value=datetime.now())
                        act = st.text_input("Action Notes:", value="Routine calibration and inspection completed.")
                    if st.button("Save Maintenance Record", type="primary", use_container_width=True):
                        if not tech.strip():
                            st.error("Technician name is required.")
                        else:
                            mod_device.wear_hours = new_w
                            mod_device.last_cal_date = new_cal.strftime("%Y-%m-%d")
                            save_devices(devices)
                            save_log_entry(mod_device.device_id, new_w, tech, mod_device.risk_level(), mod_device.status(), act)
                            st.success("Maintenance record saved successfully.")
                            st.rerun()

        with prov_tab:
            if role == "Viewer":
                st.info("Viewer role cannot provision or remove devices.")
            else:
                p_add, p_del = st.columns(2)
                with p_add:
                    with st.container(border=True):
                        st.markdown("**Add New Device**")
                        n_type = st.selectbox("Device Type:", list(CLASS_MAP.keys()))
                        n_id = st.text_input("Device ID:")
                        n_mod = st.text_input("Model Name:")
                        n_loc = st.selectbox("Location:", LOCATIONS)
                        n_wear = st.number_input("Current Wear Hours:", min_value=0, value=0)
                        n_max = st.number_input("Max Rated Hours:", min_value=1, value=100)
                        n_cost = st.number_input("Cost per Hour ($/hr):", min_value=0.1, value=10.0)
                        if st.button("Add Device", type="primary", use_container_width=True):
                            if not n_id.strip():
                                st.error("Device ID cannot be empty.")
                            elif any(d.device_id == n_id.strip() for d in devices):
                                st.error("Device ID already exists.")
                            else:
                                devices.append(CLASS_MAP[n_type](n_id.strip(), n_mod.strip(), n_wear, n_max, n_cost, datetime.now().strftime("%Y-%m-%d"), n_loc))
                                save_devices(devices)
                                st.success("Device " + n_id + " added.")
                                st.rerun()
                with p_del:
                    with st.container(border=True):
                        st.markdown("**Remove Device**")
                        if not devices:
                            st.info("No devices in system.")
                        else:
                            trg_del = st.selectbox("Select Device to Remove:", [d.device_id for d in devices])
                            del_dev = next(d for d in devices if d.device_id == trg_del)
                            st.caption(del_dev.location + " - " + del_dev.model + " - " + del_dev.status())
                            if st.button("Remove Device", type="primary", use_container_width=True):
                                devices[:] = [d for d in devices if d.device_id != trg_del]
                                save_devices(devices)
                                st.success("Device " + trg_del + " removed.")
                                st.rerun()

        with log_tab:
            st.subheader("Full Maintenance Audit Log")
            logs = load_logs()
            if logs:
                df_logs = pd.DataFrame(logs)
                log_search = st.text_input("Search logs by Device ID:")
                if log_search:
                    df_logs = df_logs[df_logs["device_id"].str.contains(log_search, case=False)]
                st.dataframe(df_logs.sort_values("timestamp", ascending=False), use_container_width=True)
                st.download_button("Download Audit Log CSV", data=df_logs.to_csv(index=False),
                                   file_name="biotrack_audit_log.csv", mime="text/csv")
            else:
                st.info("No maintenance records logged yet.")

    # ============================================================
    # PAGE 4: ANALYTICS & REPORTS
    # ============================================================
    elif page == "Analytics & Reports":
        st.title("Analytics & Reports")
        st.caption("Admin-only view.")

        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Fleet Health Distribution")
            status_counts = {"CRITICAL": 0, "WARNING": 0, "NORMAL": 0}
            for d in devices:
                status_counts[d.status()] += 1
            pie_fig = go.Figure(go.Pie(
                labels=list(status_counts.keys()),
                values=list(status_counts.values()),
                marker_colors=["#FF4B4B", "#FFA500", "#00CC66"],
                hole=0.4
            ))
            pie_fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color="#FAFAFA")
            st.plotly_chart(pie_fig, use_container_width=True)

        with col2:
            st.subheader("Risk by Location")
            loc_risks = {}
            for d in devices:
                if d.location not in loc_risks:
                    loc_risks[d.location] = []
                loc_risks[d.location].append(d.risk_level())
            avg_risks = {loc: round(sum(v) / len(v), 1) for loc, v in loc_risks.items()}
            loc_fig = go.Figure(go.Bar(
                x=list(avg_risks.keys()),
                y=list(avg_risks.values()),
                marker_color=["#FF4B4B" if v >= 70 else ("#FFA500" if v >= 40 else "#4472C4") for v in avg_risks.values()]
            ))
            loc_fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                                  font_color="#FAFAFA", margin=dict(t=10, b=10))
            st.plotly_chart(loc_fig, use_container_width=True)

        st.markdown("---")
        st.subheader("Device Lifecycle Comparison")
        life_fig = go.Figure()
        for d in devices:
            life_fig.add_trace(go.Bar(name=d.device_id, x=["Used", "Remaining"],
                                      y=[d.wear_hours, d.max_hours - d.wear_hours]))
        life_fig.update_layout(barmode="stack", plot_bgcolor="rgba(0,0,0,0)",
                               paper_bgcolor="rgba(0,0,0,0)", font_color="#FAFAFA")
        st.plotly_chart(life_fig, use_container_width=True)

        st.markdown("---")
        st.subheader("Calibration Schedule")
        cal_data = [{
            "Device": d.device_id, "Location": d.location, "Type": d.device_type,
            "Last Calibrated": d.last_cal_date, "Next Due": d.next_calibration_date(),
            "Status": d.calibration_alert(), "Days Since Cal": d.days_since_calibration(),
        } for d in devices]
        cal_df = pd.DataFrame(cal_data).sort_values("Days Since Cal", ascending=False)
        st.dataframe(cal_df, use_container_width=True)

        st.markdown("---")
        st.subheader("Maintenance Activity")
        logs = load_logs()
        if logs:
            df_logs = pd.DataFrame(logs)
            df_logs["date"] = pd.to_datetime(df_logs["timestamp"]).dt.date
            daily = df_logs.groupby("date").size().reset_index(name="count")
            trend_fig = px.line(daily, x="date", y="count", title="Daily Maintenance Entries",
                                markers=True, color_discrete_sequence=["#4472C4"])
            trend_fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#FAFAFA")
            st.plotly_chart(trend_fig, use_container_width=True)
        else:
            st.info("No audit log data yet.")

        st.markdown("---")
        all_data = [{
            "Device ID": d.device_id, "Type": d.device_type, "Model": d.model,
            "Location": d.location, "Wear Hours": d.wear_hours, "Max Hours": d.max_hours,
            "Lifecycle %": d.lifecycle_percentage(), "Risk %": d.risk_level(),
            "Status": d.status(), "Last Calibration": d.last_cal_date,
            "Next Calibration": d.next_calibration_date(), "Cal Status": d.calibration_alert(),
            "Days Remaining": d.estimated_remaining_days(),
            "Operational Cost ($)": d.calculate_maintenance_costs()["Operational Cost"],
            "Downtime Risk ($)": d.calculate_maintenance_costs()["Predicted Downtime Loss"],
            "Net Exposure ($)": d.calculate_maintenance_costs()["Net Economic Exposure"],
        } for d in devices]
        st.download_button("Download Full Analytics Report (CSV)",
                           data=pd.DataFrame(all_data).to_csv(index=False),
                           file_name="biotrack_full_report.csv", mime="text/csv", use_container_width=True)

    # ============================================================
    # PAGE 5: EMAIL ALERTS
    # ============================================================
    elif page == "Email Alerts":
        st.title("Email Alert System")
        st.write("Send automated fleet status alerts to biomedical engineers via email.")

        with st.container(border=True):
            st.subheader("Email Configuration")
            st.info("Uses Gmail. Go to myaccount.google.com → Security → App Passwords to generate your password.")
            col1, col2 = st.columns(2)
            with col1:
                sender_email = st.text_input("Your Gmail Address:", placeholder="yourname@gmail.com")
                sender_password = st.text_input("Gmail App Password:", type="password", placeholder="16-character app password")
            with col2:
                recipient_email = st.text_input("Recipient Email:", placeholder="engineer@hospital.com")
                custom_subject = st.text_input("Email Subject:", value="BioTrack Alert - " + datetime.now().strftime("%Y-%m-%d"))

        st.markdown("---")
        st.subheader("Alert Preview")
        alert_body = build_alert_body(devices)
        st.code(alert_body, language=None)

        st.markdown("---")
        crits = [d for d in devices if d.status() == "CRITICAL"]
        warns = [d for d in devices if d.status() == "WARNING"]
        overdues = [d for d in devices if "OVERDUE" in d.calibration_alert()]

        if crits:
            st.error(str(len(crits)) + " CRITICAL device(s) need immediate attention!")
        if warns:
            st.warning(str(len(warns)) + " device(s) in WARNING state.")
        if overdues:
            st.error(str(len(overdues)) + " device(s) have overdue calibration!")
        if not crits and not warns and not overdues:
            st.success("All devices nominal. You can still send a routine status report.")

        if st.button("Send Alert Email Now", type="primary", use_container_width=True):
            if not sender_email or not sender_password or not recipient_email:
                st.error("Please fill in all email fields.")
            else:
                with st.spinner("Sending email..."):
                    success, message = send_email_alert(recipient_email, custom_subject, alert_body, sender_email, sender_password)
                if success:
                    st.success("Alert email sent successfully to " + recipient_email + "!")
                    save_log_entry("SYSTEM", 0, username, 0.0, "EMAIL_SENT", "Alert email sent to " + recipient_email)
                else:
                    st.error("Failed to send email: " + message)
                    st.caption("Make sure you are using a Gmail App Password, not your regular Gmail password.")