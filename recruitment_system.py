import streamlit as st
import pandas as pd
from datetime import datetime

# --- Page Configuration ---
st.set_page_config(
    page_title="Recruitment Management System",
    page_icon="📄",
    layout="wide"
)

# --- Session State Initialization ---
# This function sets up the initial data structures in session_state if they don't exist.
# Using session_state allows data to persist across reruns within a user's session.
def initialize_session_state():
    # Initialize job data based on case study requirements
    if 'jobs' not in st.session_state:
        st.session_state.jobs = pd.DataFrame([
            {'ID': 1, 'Title': 'Senior Python Developer', 'Department': 'Technology', 'Description': 'Build amazing things with Python and Streamlit.', 'Status': 'Open', 'Posted Date': datetime(2025, 9, 20).date()},
            {'ID': 2, 'Title': 'Data Scientist', 'Department': 'Analytics', 'Description': 'Analyze data and generate insights.', 'Status': 'Open', 'Posted Date': datetime(2025, 9, 18).date()},
            {'ID': 3, 'Title': 'Project Manager', 'Department': 'Management', 'Description': 'Lead projects from inception to completion.', 'Status': 'Closed', 'Posted Date': datetime(2025, 9, 15).date()}
        ])
        st.session_state.job_id_counter = 4

    # Initialize application data
    if 'applications' not in st.session_state:
        st.session_state.applications = pd.DataFrame(columns=[
            'App_ID', 'JobID', 'Candidate Name', 'Candidate Email', 'Resume Filename', 'Status', 'Application Date'
        ])
        st.session_state.app_id_counter = 1

    # Simulate user login state
    if 'user_role' not in st.session_state:
        st.session_state.user_role = 'Unauthenticated'


# Call the initialization function at the start of the script
initialize_session_state()

# --- Sidebar for User Role Selection (Simulates Login) ---
st.sidebar.title("System Access")
st.sidebar.markdown("Select your role to simulate logging in.")
role = st.sidebar.radio(
    "Choose Role:",
    ('Applicant', 'Recruiter'),
    index=0 if st.session_state.user_role == 'Applicant' else 1
)

if role:
    st.session_state.user_role = role

st.sidebar.markdown("---")
st.sidebar.info(f"Logged in as: **{st.session_state.user_role}**")
st.sidebar.markdown("---")

# =====================================================================================
# --- RECRUITER DASHBOARD ---
# =====================================================================================
if st.session_state.user_role == 'Recruiter':
    st.title("💼 Recruiter Dashboard")
    st.markdown("Manage job postings and review candidate applications.")

    # --- Feature from Sprint 1: Job Posting (Employer) ---
    with st.expander("📝 Post a New Job", expanded=False):
        with st.form("new_job_form", clear_on_submit=True):
            job_title = st.text_input("Job Title")
            job_department = st.text_input("Department")
            job_description = st.text_area("Job Description")
            submitted = st.form_submit_button("Post Job")

            if submitted:
                if job_title and job_department and job_description:
                    new_job_id = st.session_state.job_id_counter
                    new_job = pd.DataFrame([{
                        'ID': new_job_id, 'Title': job_title, 'Department': job_department,
                        'Description': job_description, 'Status': 'Open', 'Posted Date': datetime.now().date()
                    }])
                    st.session_state.jobs = pd.concat([st.session_state.jobs, new_job], ignore_index=True)
                    st.session_state.job_id_counter += 1
                    st.success(f"Successfully posted job: {job_title}")
                else:
                    st.error("Please fill out all fields to post a job.")

    st.markdown("---")

    # --- Feature from Sprint 2: Application Tracking System (ATS) ---
    st.header("📊 Application Tracking System")

    if st.session_state.jobs.empty:
        st.info("No jobs have been posted yet.")
    else:
        # Display jobs sorted by status and then date
        sorted_jobs = st.session_state.jobs.sort_values(by=['Status', 'Posted Date'], ascending=[True, False])
        for index, job in sorted_jobs.iterrows():
            status_color = "green" if job['Status'] == 'Open' else "red"
            st.subheader(f"{job['Title']} (`Status`: :{status_color}[{job['Status']}])")

            job_applications = st.session_state.applications[st.session_state.applications['JobID'] == job['ID']]
            st.write(f"Received **{len(job_applications)}** application(s).")

            if not job_applications.empty:
                # Use columns for a cleaner layout of applications
                for app_index, app in job_applications.iterrows():
                    col1, col2, col3 = st.columns([2, 2, 2])
                    with col1:
                        st.write(f"**Candidate:** {app['Candidate Name']}")
                        st.caption(f"Email: {app['Candidate Email']}")
                    with col2:
                        st.write(f"**Resume:**")
                        st.caption(f"{app['Resume Filename']}")
                    with col3:
                        # ATS Status transitions
                        current_status_index = ['Applied', 'Shortlisted', 'Interview', 'Rejected', 'Offer'].index(app['Status'])
                        new_status = st.selectbox(
                            "Update Status",
                            ['Applied', 'Shortlisted', 'Interview', 'Rejected', 'Offer'],
                            index=current_status_index,
                            key=f"status_{app['App_ID']}"
                        )
                        if new_status != app['Status']:
                            st.session_state.applications.loc[st.session_state.applications['App_ID'] == app['App_ID'], 'Status'] = new_status
                            st.success(f"Status for {app['Candidate Name']} updated to {new_status}.")
                            st.rerun()
                    st.markdown("---")
            st.markdown("---")


# =====================================================================================
# --- APPLICANT JOB BOARD ---
# =====================================================================================
elif st.session_state.user_role == 'Applicant':
    st.title("🔍 Job Board")
    st.markdown("Browse and apply for open positions.")

    open_jobs = st.session_state.jobs[st.session_state.jobs['Status'] == 'Open']

    if open_jobs.empty:
        st.info("There are currently no open positions. Please check back later.")
    else:
        # Display jobs sorted by most recent
        for index, job in open_jobs.sort_values(by='Posted Date', ascending=False).iterrows():
            st.subheader(job['Title'])
            st.caption(f"Department: {job['Department']} | Posted on: {job['Posted Date']}")
            st.write(job['Description'])

            # --- Feature from Sprint 1: Apply to Job (basic) & Sprint 2: Resume Upload ---
            with st.expander("Apply for this Job"):
                with st.form(f"apply_form_{job['ID']}", clear_on_submit=True):
                    candidate_name = st.text_input("Your Full Name")
                    candidate_email = st.text_input("Your Email Address")
                    # Resume Upload functionality
                    uploaded_resume = st.file_uploader("Upload Your Resume (PDF, DOCX)", type=['pdf', 'docx'], key=f"resume_{job['ID']}")

                    apply_button = st.form_submit_button("Submit Application")

                    if apply_button:
                        if candidate_name and candidate_email and uploaded_resume:
                            new_app_id = st.session_state.app_id_counter
                            new_application = pd.DataFrame([{
                                'App_ID': new_app_id, 'JobID': job['ID'], 'Candidate Name': candidate_name,
                                'Candidate Email': candidate_email, 'Resume Filename': uploaded_resume.name,
                                'Status': 'Applied', 'Application Date': datetime.now().date()
                            }])
                            st.session_state.applications = pd.concat([st.session_state.applications, new_application], ignore_index=True)
                            st.session_state.app_id_counter += 1
                            st.success("Your application has been submitted successfully!")
                            st.balloons()
                        else:
                            st.error("Please fill out all fields and upload a resume before submitting.")
            st.markdown("---")
