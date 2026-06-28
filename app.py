# app.py
import streamlit as st
import anthropic
import time
from fpdf import FPDF

#Page Config
st.set_page_config(page_title="Resume Tailor", page_icon=":)", layout="centered")

# Basic Authentication
if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False

if not st.session_state["authenticated"]:
    st.title("Access Restricted")
    user_password = st.text_input("Enter the access password:", type="password")
    if st.button("Unlock Tool"):
        if user_password == st.secrets["APP_PASSWORD"]:
            st.session_state["authenticated"] = True
            st.rerun()
        else:
            st.error("Incorrect password. Please try again.")
    st.stop()

#Initialize Claude using Secrets
client = anthropic.Anthropic(api_key=st.secrets["ANTHROPIC_API_KEY"])

st.title("Resume Generator")
st.write("Paste a job description below.")

#User Inputs
# Hardcode your actual master resume text inside the triple quotes below so they don't have to re-paste it.
LIANA_MASTER_RESUME = """
[
LIANA CAVANAUGH
Tulsa, OK (Remote) (or porto portugal) | Email: Liabri05@gmail.com https://www.linkedin.com/in/liana-cavanaugh-878848295
Detail-oriented Project & Program Support professional with hands-on experience in workflow automation, documentation management, and internal tooling using Microsoft Power Platform, SharePoint, and Excel. Skilled at supporting project managers, organizing complex documentation, coordinating cross-team communication, and building small automation tools to improve operational efficiency. Strong technical aptitude with scripting/automation exposure and a passion for learning new technologies. Ability to learn. Marketing and communications skills. Small technical projects like resume building tools, job search tools. Willing generalist, perfect for a little bit of everything. 




PROFESSIONAL EXPERIENCE
Connect-ED Consulting Firm - Project Coordinator; Remote: Sept 2024 to Present
Spearheaded the documentation of 36+ government contracts totaling $500K+ each for audit readiness.
Built and maintained internal tracking systems and documentation structures across SharePoint and cloud platforms.
Automated repetitive operational tasks using Power Automate, improving workflow efficiency and reducing manual processing.
Oral Roberts University - Social Media Intern; Hybrid: Aug 2025 to Jan 2026
Draft, schedule, and publish content across ORUs official social media platforms, elevating student life and campus engagement.
Develop creative concepts for campaigns (e.g., #MoreThanORU, #), aligning messaging with brand voice and target audiences.
Congressional Campaign - Constituent Relations and Research Intern; Tulsa, OK: May 2024 to Aug 2024
Scheduled outreach communications and supported CRM-style tracking of voter data.
Drafted reports and summaries to support communication initiatives.
Used automation tools to streamline follow-up processes and email outreach.
House of Representatives - Congressional Intern; Tulsa, OK: Jan 2024 to Apr 2024
Maintained detailed constituent records and organized data for legislative research.
Drafted internal reports and ensured clear communication through digital correspondence




TECHNICAL & CORE SKILLS

Automation & Tools: Microsoft Power Automate, SharePoint documentation systems, Excel (formulas, reporting workflows), R, SQL, Python. Office 365

Technical Exposure: Workflow automation logic, Data organization, Parsing, Structured reporting, SQL queries, Project management, operation improvements, beautifulsoup, vs studio, data visualization, power apps


Project & Program Support: Documentation management, Compliance organization, Meeting coordination, Cross-team communication, Remote collaboration, Workflow tracking

Communication: Professional written English, Stakeholder correspondence, Clear documentation, creative writing, research, marketing abilities



EDUCATION AND CERTIFICATIONS

Western Governors University (WGU): Bachelor of Science in IT Management — June, 2026

Google Data Analytics with R: Data cleaning, Analysis, and Visualization — Feb 2026

"""

st.subheader("Target Job Parameters")
job_title = st.text_input("Job Title", placeholder="e.g., Senior Project Coordinator")
job_description = st.text_area("Paste the Job Description here:", height=250)

def generate_pdf(text_content):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=11)
    for line in text_content.split('\n'):
        clean_line = line.encode('latin-1', 'ignore').decode('latin-1')
        pdf.cell(0, 6, txt=clean_line, ln=True)
    return pdf.output()


MAX_REQUESTS = 1
TIME_WINDOW = 60  # in seconds

# Initialize a tracking list in the user's session (unless it already exists)
if "request_timestamps" not in st.session_state:
    st.session_state["request_timestamps"] = []
else:
    # CHECK THE RATE LIMIT
    current_time = time.time()
    
    # Clean timestamps older than 60s
    st.session_state["request_timestamps"] = [
        t for t in st.session_state["request_timestamps"] if current_time - t < TIME_WINDOW
    ]
    
    # check threshold
    if len(st.session_state["request_timestamps"]) >= MAX_REQUESTS:
        oldest_request = st.session_state["request_timestamps"][0]
        seconds_left = int(TIME_WINDOW - (current_time - oldest_request))
        st.error(f"Rate limit exceeded. Please wait {seconds_left} seconds before generating another resume.")
    else:
        # log successful click timestamp
        st.session_state["request_timestamps"].append(current_time)
            
# Trigger
if st.button("Generate Tailored Resume", type="primary"):
    if not job_description:
        st.warning("Please provide a job description to initiate the optimization process.")
    else:
        with st.spinner("Claude is analyzing requirements and rewriting keywords..."):
            try:
                # System instructions for preventing AI hallucinations
                prompt_content = f"""
                You are an expert technical resume writer. Your task is to customize the provided Master Resume to align perfectly with the target Job Description.
                
                Guidelines:
                1. Do not invent false experience, tools, metrics, or certifications.
                2. Dynamically prioritize and highlight the skills, tools, and technical competencies listed in the Master Resume that map directly to the target responsibilities.
                3. Rewrite bullet points to mirror the professional vocabulary and action verbs used in the job description while maintaining the truth of the original metrics.
                4. Make resume universally ATS-friendly by ensuring all formatting is simple and consistent, and that keywords are naturally integrated.
                5. Make candidate as appealing as possible.
                6. Output ONLY the beautifully formatted markdown of the new resume. Do not include any chat commentary or conversational padding.
                
                Target Job Title: {job_title}
                
                Target Job Description:
                {job_description}
                
                Master Resume Base:
                {LIANA_MASTER_RESUME}
                """

                # Call Claude
                message = client.messages.create(
                    model="claude-sonnet-4-6",
                    max_tokens=4000,
                    temperature=0.2,
                    messages=[
                        {"role": "user", "content": prompt_content}
                    ]
                )
                
                # Extract output response string
                customized_resume = message.content[0].text
                
                st.success("Optimization Complete. Go to markdowntopdf.com to create pdf from markdown.")
                st.markdown("### Your Resume")
                st.markdown(customized_resume)

                # Add download option for markdown text file
                col1, col2 = st.columns(2)

                with col1:
                    st.download_button(
                        label="Download Markdown File and convert on markdowntopdf.com",
                        data=customized_resume,
                        file_name=f"Resume_{job_title.replace(' ', '_') if job_title else 'Tailored'}.md",
                        mime="text/markdown"
                    )

            except Exception as e:
                    st.error(f"An infrastructure error occurred during generation: {e}")