import streamlit as st
import pandas as pd
from datetime import datetime

# --- Page Configuration ---
st.set_page_config(
    page_title="Recruitment Management System",
    page_icon=" briefcase",
    layout="wide"
)

# --- Session State Initialization ---
# This function sets up the initial data structures in session_state if they don't exist.
# Using session_state allows data to persist across reruns within a user's session.
def initialize_session_state():
    if 'jobs' not in st.session_state:
        # Start with some sample jobs
        st.session_state.jobs = pd.DataFrame([
            {'ID': 1, 'Title': 'Senior Python Developer', 'Department': 'Technology', 'Description': 'Build amazing things with Python and Streamlit.', 'Status': 'Open', 'Posted Date': datetime.now().date()},
            {'ID': 2, 'Title': 'Data Scientist', 'Department': 'Analytics', 'Description': 'Analyze data and generate insights.', 'Status': 'Open', 'Posted Date': datetime.now().date()},
            {'ID': 3, 'Title': 'Project Manager', 'Department': 'Management', 'Description': 'Lead projects from inception to completion.', 'Status': 'Closed', 'Posted Date': datetime.now().date()}
        ])
        st.session_state.job_id_counter = 4

    if 'applications' not in st.session_state:
        # Start with some sample applications
        st.session_state.applications = pd.DataFrame(columns=[
            'ID', 'JobID', 'Candidate Name', 'Candidate Email', 'Resume Summary', 'Status', 'Application Date'
        ])
        st.session_state.app_id_counter = 1

# Call the initialization function at the start of the script
initialize_session_state()

# --- Main App Logic ---
st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", ["Recruiter Dashboard", "Candidate Job Board"])
st.sidebar.markdown("---")
st.sidebar.info("This is a demo app. Data will reset on closing the browser tab.")

# =====================================================================================
# --- RECRUITER DASHBOARD ---
# =====================================================================================
if page == "Recruiter Dashboard":
    st.title(" HR Recruiter Dashboard")
    st.markdown("Manage job postings and review candidate applications.")

    # --- Section: Post a New Job ---
    with st.expander(" Post a New Job", expanded=False):
        with st.form("new_job_form", clear_on_submit=True):
            job_title = st.text_input("Job Title")
            job_department = st.text_input("Department")
            job_description = st.text_area("Job Description")
            submitted = st.form_submit_button("Post Job")

            if submitted:
                if job_title and job_department and job_description:
                    new_job_id = st.session_state.job_id_counter
                    new_job = pd.DataFrame([{
                        'ID': new_job_id,
                        'Title': job_title,
                        'Department': job_department,
                        'Description': job_description,
                        'Status': 'Open',
                        'Posted Date': datetime.now().date()
                    }])
                    st.session_state.jobs = pd.concat([st.session_state.jobs, new_job], ignore_index=True)
                    st.session_state.job_id_counter += 1
                    st.success(f"Successfully posted job: {job_title}")
                else:
                    st.error("Please fill out all fields to post a job.")

    st.markdown("---")

    # --- Section: Manage Jobs and Applications ---
    st.header("Manage Jobs & Applications")

    if st.session_state.jobs.empty:
        st.info("No jobs have been posted yet. Use the form above to create one.")
    else:
        for index, job in st.session_state.jobs.iterrows():
            st.subheader(f"{job['Title']} (Department: {job['Department']})")
            
            col1, col2, col3 = st.columns([3, 1, 1])
            with col1:
                st.markdown(f"**Status:** {job['Status']}")
            with col2:
                # Button to close a job posting
                if job['Status'] == 'Open':
                    if st.button("Close Job", key=f"close_{job['ID']}"):
                        st.session_state.jobs.loc[st.session_state.jobs['ID'] == job['ID'], 'Status'] = 'Closed'
                        st.rerun()
            with col3:
                 # Button to reopen a job posting
                if job['Status'] == 'Closed':
                    if st.button("Re-open Job", key=f"reopen_{job['ID']}"):
                        st.session_state.jobs.loc[st.session_state.jobs['ID'] == job['ID'], 'Status'] = 'Open'
                        st.rerun()

            # --- View Applications for a specific job ---
            job_applications = st.session_state.applications[st.session_state.applications['JobID'] == job['ID']]

            if job_applications.empty:
                st.write("No applications received for this job yet.")
            else:
                st.write(f"**{len(job_applications)} Application(s):**")
                
                # Display applications in a more structured layout
                for app_index, app in job_applications.iterrows():
                    st.markdown(f"**Candidate:** {app['Candidate Name']} ({app['Candidate Email']})")
                    st.markdown(f"**Resume Summary:** {app['Resume Summary']}")
                    
                    # Selectbox for changing application status
                    new_status = st.selectbox(
                        "Update Status",
                        ['Applied', 'Shortlisted', 'Interviewing', 'Rejected', 'Hired'],
                        index=['Applied', 'Shortlisted', 'Interviewing', 'Rejected', 'Hired'].index(app['Status']),
                        key=f"status_{app['ID']}"
                    )
                    
                    # If status is changed, update the dataframe
                    if new_status != app['Status']:
                        st.session_state.applications.loc[st.session_state.applications['ID'] == app['ID'], 'Status'] = new_status
                        st.success(f"Status for {app['Candidate Name']} updated to {new_status}.")
                        st.rerun() # Rerun to reflect changes immediately
                    
                    st.markdown("---")
            st.markdown("---")


# =====================================================================================
# --- CANDIDATE JOB BOARD ---
# =====================================================================================
elif page == "Candidate Job Board":
    st.title("Find Your Next Opportunity")
    st.markdown("Browse and apply for open positions at our company.")
    
    # Filter for only open jobs
    open_jobs = st.session_state.jobs[st.session_state.jobs['Status'] == 'Open']

    if open_jobs.empty:
        st.info("There are currently no open positions. Please check back later.")
    else:
        for index, job in open_jobs.iterrows():
            st.subheader(job['Title'])
            st.markdown(f"**Department:** {job['Department']}")
            st.write(job['Description'])

            with st.expander("Apply for this Job"):
                with st.form(f"apply_form_{job['ID']}", clear_on_submit=True):
                    candidate_name = st.text_input("Your Name")
                    candidate_email = st.text_input("Your Email")
                    resume_summary = st.text_area("Resume Summary / Cover Letter")
                    apply_button = st.form_submit_button("Submit Application")

                    if apply_button:
                        if candidate_name and candidate_email and resume_summary:
                            new_app_id = st.session_state.app_id_counter
                            new_application = pd.DataFrame([{
                                'ID': new_app_id,
                                'JobID': job['ID'],
                                'Candidate Name': candidate_name,
                                'Candidate Email': candidate_email,
                                'Resume Summary': resume_summary,
                                'Status': 'Applied',
                                'Application Date': datetime.now().date()
                            }])
                            st.session_state.applications = pd.concat([st.session_state.applications, new_application], ignore_index=True)
                            st.session_state.app_id_counter += 1
                            st.success("Your application has been submitted successfully!")
                            st.balloons()
                        else:
                            st.error("Please fill out all fields before submitting.")
            st.markdown("---")