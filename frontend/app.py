import os
import streamlit as st
import requests
from dotenv import load_dotenv

# Load env variables
load_dotenv()

# Configure page settings with custom title and emoji
st.set_page_config(
    page_title="RAG Community Matchmaker",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API endpoint configuration
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

# Inject premium CSS styles (Glassmorphism, custom typography, animations, text gradients)
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');

/* Apply modern font family */
html, body, [class*="css"], .stMarkdown {
    font-family: 'Plus Jakarta Sans', sans-serif;
}

/* Gradient Title */
.main-header {
    background: linear-gradient(135deg, #6366f1 10%, #a855f7 50%, #ec4899 90%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-size: 2.8rem;
    font-weight: 800;
    text-align: center;
    margin-bottom: 5px;
    letter-spacing: -0.02em;
}

.sub-header {
    font-size: 1.15rem;
    color: #9ca3af;
    text-align: center;
    margin-bottom: 30px;
    font-weight: 400;
}

/* Glassmorphic Profile Card */
.profile-card {
    background: rgba(255, 255, 255, 0.02);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border: 1px solid rgba(255, 255, 255, 0.07);
    border-radius: 18px;
    padding: 24px;
    margin-bottom: 20px;
    box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3);
    transition: all 0.4s cubic-bezier(0.16, 1, 0.3, 1);
}

.profile-card:hover {
    transform: translateY(-6px);
    border-color: rgba(168, 85, 247, 0.4);
    box-shadow: 0 16px 48px 0 rgba(168, 85, 247, 0.15);
    background: rgba(255, 255, 255, 0.04);
}

.card-title {
    font-size: 1.35rem;
    font-weight: 700;
    color: #f3f4f6;
    margin: 0 0 4px 0;
}

.card-college {
    font-size: 0.85rem;
    color: #9ca3af;
    font-weight: 500;
    margin-bottom: 12px;
}

.card-bio {
    font-size: 0.92rem;
    color: #d1d5db;
    line-height: 1.6;
    margin-bottom: 16px;
}

/* Badge System */
.badge-container {
    margin-bottom: 14px;
}

.badge {
    display: inline-block;
    padding: 4px 10px;
    border-radius: 20px;
    font-size: 0.72rem;
    font-weight: 600;
    margin: 3px 6px 3px 0;
    text-transform: uppercase;
    letter-spacing: 0.03em;
}

.badge-skill {
    background: rgba(99, 102, 241, 0.12);
    color: #a5b4fc;
    border: 1px solid rgba(99, 102, 241, 0.25);
}

.badge-interest {
    background: rgba(236, 72, 153, 0.12);
    color: #f9a8d4;
    border: 1px solid rgba(236, 72, 153, 0.25);
}

/* Glowing RAG Rationale Box */
.ai-glowing-box {
    background: linear-gradient(135deg, rgba(168, 85, 247, 0.03) 0%, rgba(99, 102, 241, 0.03) 100%);
    border: 1px solid rgba(168, 85, 247, 0.22);
    border-radius: 20px;
    padding: 28px;
    margin-top: 15px;
    margin-bottom: 35px;
    box-shadow: 0 10px 40px rgba(168, 85, 247, 0.06);
}

.ai-header {
    display: flex;
    align-items: center;
    font-size: 1.25rem;
    font-weight: 700;
    color: #e9d5ff;
    margin-bottom: 15px;
}

.ai-icon {
    font-size: 1.5rem;
    margin-right: 10px;
}

.ai-body {
    font-size: 0.95rem;
    color: #e5e7eb;
    line-height: 1.7;
}

/* GitHub Link */
.github-btn {
    display: inline-flex;
    align-items: center;
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.1);
    color: #e5e7eb;
    padding: 6px 14px;
    border-radius: 8px;
    text-decoration: none;
    font-size: 0.82rem;
    font-weight: 500;
    transition: all 0.3s;
}

.github-btn:hover {
    background: #24292e;
    color: #ffffff;
    border-color: #24292e;
    transform: translateY(-2px);
}

/* Health badges */
.status-badge {
    display: inline-block;
    padding: 4px 12px;
    border-radius: 6px;
    font-size: 0.85rem;
    font-weight: 600;
    text-align: center;
}
.status-connected {
    background-color: rgba(16, 185, 129, 0.15);
    color: #34d399;
    border: 1px solid rgba(16, 185, 129, 0.3);
}
.status-disconnected {
    background-color: rgba(239, 68, 68, 0.15);
    color: #f87171;
    border: 1px solid rgba(239, 68, 68, 0.3);
}
</style>
""", unsafe_allow_html=True)

# Main Dashboard Title
st.markdown('<div class="main-header">RAG Community Matchmaker</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Assemble your dream project team using Semantic Search and AI RAG Recommendations</div>', unsafe_allow_html=True)

# Navigation tabs
tab_match, tab_registry, tab_join, tab_health = st.tabs([
    "🚀 Find Teammates", 
    "👥 Community Registry", 
    "✍️ Join the Community", 
    "⚙️ System Status"
])

# Helpers
def get_badge_list_html(items, badge_class):
    return "".join(f'<span class="badge {badge_class}">{item}</span>' for item in items)

# 1. FIND TEAMMATES TAB
with tab_match:
    st.markdown("### Find Your Ideal Project Teammates")
    st.write("Enter your desired stack, project interests, and requirements. The semantic AI will query the community database to pair you with the best profiles, explained by Llama 3.")
    
    # Initialize some default popular skills/interests in case db is empty
    default_skills = ["Python", "FastAPI", "React", "JavaScript", "Go", "Docker", "Kubernetes", "PyTorch", "Tailwind CSS", "SQL", "Figma", "Firebase", "AWS"]
    default_interests = ["AI/ML Integrations", "Web Development", "UI/UX Design", "Distributed Systems", "Mobile Apps", "Cloud Computing", "Generative AI", "Fintech"]
    
    # Try fetching real skills and interests dynamically from database
    try:
        res = requests.get(f"{BACKEND_URL}/users")
        if res.status_code == 200:
            users_list = res.json()
            # Extract unique skills & interests
            all_skills = set()
            all_interests = set()
            for u in users_list:
                all_skills.update(u.get('skills', []))
                all_interests.update(u.get('interests', []))
            
            # Update defaults if database has values
            if all_skills:
                default_skills = sorted(list(all_skills))
            if all_interests:
                default_interests = sorted(list(all_interests))
    except Exception:
        pass # Fallback to defaults

    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown("#### Match Criteria")
        selected_skills = st.multiselect("Desired Skills", options=default_skills, default=default_skills[:2] if len(default_skills) >= 2 else None)
        selected_interests = st.multiselect("Desired Interests", options=default_interests, default=default_interests[:1] if len(default_interests) >= 1 else None)
        limit = st.slider("Number of Matches", min_value=1, max_value=5, value=3)
        
        search_btn = st.button("🔍 Find Matches", use_container_width=True, type="primary")
        
    with col2:
        if search_btn:
            if not selected_skills and not selected_interests:
                st.error("Please select at least one skill or interest to perform a match.")
            else:
                with st.spinner("Analyzing profiles and running RAG model..."):
                    try:
                        payload = {
                            "skills": selected_skills,
                            "interests": selected_interests,
                            "limit": limit
                        }
                        response = requests.post(f"{BACKEND_URL}/match", json=payload)
                        
                        if response.status_code == 200:
                            data = response.json()
                            matches = data.get("matches", [])
                            ai_explanation = data.get("ai_explanation", "")
                            
                            # Render RAG reasoning
                            st.markdown(f"""
                            <div class="ai-glowing-box">
                                <div class="ai-header">
                                    <span class="ai-icon">🧠</span>
                                    <span>AI Matchmaker Recommendation</span>
                                </div>
                                <div class="ai-body">{ai_explanation.replace(chr(10), '<br>')}</div>
                            </div>
                            """, unsafe_allow_html=True)
                            
                            # Render matches in cards
                            st.markdown("#### Recommended Teammates")
                            if not matches:
                                st.warning("No matches found based on your criteria.")
                            else:
                                for match in matches:
                                    skills_badges = get_badge_list_html(match['skills'], 'badge-skill')
                                    interests_badges = get_badge_list_html(match['interests'], 'badge-interest')
                                    
                                    # Card layout
                                    st.markdown(f"""
                                    <div class="profile-card">
                                        <div style="display: flex; justify-content: space-between; align-items: start;">
                                            <div>
                                                <div class="card-title">{match['name']}</div>
                                                <div class="card-college">🏫 {match['college']}</div>
                                            </div>
                                            <div style="text-align: right;">
                                                <span style="font-size: 0.8rem; color: #a855f7; font-weight: bold; background: rgba(168, 85, 247, 0.1); padding: 4px 8px; border-radius: 6px;">
                                                    Match: {int(match['score'] * 100)}%
                                                </span>
                                            </div>
                                        </div>
                                        <div class="badge-container">
                                            {skills_badges}
                                            {interests_badges}
                                        </div>
                                        <div class="card-bio">{match['bio']}</div>
                                        <div style="margin-bottom: 12px; font-size: 0.9rem; color: #e5e7eb;">
                                            <strong>Key Experience:</strong> {match['experience']}
                                        </div>
                                        <a href="{match['github']}" target="_blank" class="github-btn">
                                            💻 Github Profile
                                        </a>
                                    </div>
                                    """, unsafe_allow_html=True)
                        else:
                            st.error(f"Error executing match: {response.json().get('detail', 'Unknown error')}")
                    except Exception as e:
                        st.error(f"Could not connect to backend at {BACKEND_URL}: {e}")
        else:
            st.info("👈 Set your criteria on the left and click **Find Matches** to execute RAG recommendations.")

# 2. COMMUNITY REGISTRY TAB
with tab_registry:
    st.markdown("### Student Community Directory")
    st.write("Browse registered student profiles. Click their Github links to view their work.")
    
    with st.spinner("Loading directory..."):
        try:
            response = requests.get(f"{BACKEND_URL}/users")
            if response.status_code == 200:
                users = response.json()
                if not users:
                    st.warning("No profiles registered in the community database yet. Be the first to register!")
                else:
                    # Implement 2-column layout for profiles grid
                    col_left, col_right = st.columns(2)
                    for idx, user in enumerate(users):
                        skills_badges = get_badge_list_html(user['skills'], 'badge-skill')
                        interests_badges = get_badge_list_html(user['interests'], 'badge-interest')
                        
                        card_html = f"""
                        <div class="profile-card">
                            <div class="card-title">{user['name']}</div>
                            <div class="card-college">🏫 {user['college']}</div>
                            <div class="badge-container">
                                {skills_badges}
                                {interests_badges}
                            </div>
                            <div class="card-bio">{user['bio']}</div>
                            <div style="margin-bottom: 12px; font-size: 0.9rem; color: #e5e7eb;">
                                <strong>Experience:</strong> {user['experience']}
                            </div>
                            <a href="{user['github']}" target="_blank" class="github-btn">
                                💻 Github Profile
                            </a>
                        </div>
                        """
                        # Alternate cards between columns
                        if idx % 2 == 0:
                            col_left.markdown(card_html, unsafe_allow_html=True)
                        else:
                            col_right.markdown(card_html, unsafe_allow_html=True)
            else:
                st.error("Failed to load profiles from database.")
        except Exception as e:
            st.error(f"Could not connect to backend at {BACKEND_URL}: {e}")

# 3. JOIN THE COMMUNITY TAB
with tab_join:
    st.markdown("### Register Your Student Profile")
    st.write("Join the developer matching pool! Add your skills, bio, and experience to get recommended for hackathons and projects.")
    
    with st.form("registration_form", clear_on_submit=True):
        name = st.text_input("Full Name *", placeholder="e.g. Aarav Mehta")
        college = st.text_input("College / University *", placeholder="e.g. IIT Bombay")
        
        col_form1, col_form2 = st.columns(2)
        with col_form1:
            skills_input = st.text_input("Skills (comma-separated) *", placeholder="e.g. Python, FastAPI, React, Docker")
        with col_form2:
            interests_input = st.text_input("Fields of Interest (comma-separated) *", placeholder="e.g. Web Development, GenAI, DevOps")
            
        github = st.text_input("GitHub Profile Link *", placeholder="e.g. https://github.com/your-username")
        experience = st.text_area("Experience / Project Summary *", placeholder="Briefly describe key projects or experiences you've completed (min 10 characters)")
        bio = st.text_area("Short Bio *", placeholder="Tell the community about yourself (min 10 characters)")
        
        submit_btn = st.form_submit_button("🚀 Submit Profile", use_container_width=True)
        
        if submit_btn:
            # Inputs validation
            if not name or not college or not skills_input or not interests_input or not github or not experience or not bio:
                st.error("All fields are mandatory. Please fill in the missing information.")
            elif len(experience) < 10 or len(bio) < 10:
                st.error("Experience and Bio must be at least 10 characters long.")
            elif not ("github.com" in github.lower()):
                st.error("Please provide a valid GitHub profile URL.")
            else:
                # Format request payload
                skills = [s.strip() for s in skills_input.split(",") if s.strip()]
                interests = [i.strip() for i in interests_input.split(",") if i.strip()]
                
                payload = {
                    "name": name,
                    "college": college,
                    "skills": skills,
                    "interests": interests,
                    "github": github,
                    "experience": experience,
                    "bio": bio
                }
                
                with st.spinner("Registering your profile and generating embeddings..."):
                    try:
                        response = requests.post(f"{BACKEND_URL}/register", json=payload)
                        if response.status_code == 201:
                            st.success(f"🎉 Welcome, {name}! Your profile has been successfully registered and indexed.")
                        else:
                            st.error(f"Registration failed: {response.json().get('detail', 'Unknown error')}")
                    except Exception as e:
                        st.error(f"Could not connect to backend: {e}")

# 4. SYSTEM HEALTH TAB
with tab_health:
    st.markdown("### System Services & Health Status")
    st.write("Monitor integrations and backend services of the RAG Community Matchmaker platform.")
    
    try:
        response = requests.get(f"{BACKEND_URL}/health")
        if response.status_code == 200:
            health_data = response.json()
            
            # Displays statuses
            c_db, c_pinecone, c_groq = st.columns(3)
            
            with c_db:
                st.markdown("#### SQLite Local Storage")
                db_status = health_data.get("sqlite_db")
                if db_status == "connected":
                    st.markdown('<div class="status-badge status-connected">Connected</div>', unsafe_allow_html=True)
                else:
                    st.markdown('<div class="status-badge status-disconnected">Offline</div>', unsafe_allow_html=True)
                st.write("Stores structured data, name, college, github, and profile metadata locally.")
                
            with c_pinecone:
                st.markdown("#### Pinecone DB")
                pinecone_status = health_data.get("pinecone_connection")
                if pinecone_status == "connected":
                    st.markdown('<div class="status-badge status-connected">Active</div>', unsafe_allow_html=True)
                elif pinecone_status == "disconnected":
                    st.markdown('<div class="status-badge status-disconnected">Unconfigured</div>', unsafe_allow_html=True)
                else:
                    st.markdown('<div class="status-badge status-disconnected">Error</div>', unsafe_allow_html=True)
                st.write("Stores vector representations and performs cosine-similarity matching of student query embeddings.")
                
            with c_groq:
                st.markdown("#### Groq AI Service")
                groq_status = "connected" if health_data.get("configuration", {}).get("groq_active", False) or requests.get(f"{BACKEND_URL}/").json().get("configuration", {}).get("groq_active") else "disconnected"
                
                if groq_status == "connected":
                    st.markdown('<div class="status-badge status-connected">Active</div>', unsafe_allow_html=True)
                else:
                    st.markdown('<div class="status-badge status-disconnected">Unconfigured</div>', unsafe_allow_html=True)
                st.write("Powers the LangChain RAG pipeline to explain matchmaking logic using the Llama 3 model.")
                
            st.divider()
            
            # Diagnostic checks message
            if pinecone_status == "disconnected" or groq_status == "disconnected":
                st.info("💡 **Developer Notice**: Some AI features are running in fallback mode because API keys are not fully configured. To activate complete RAG capabilities, copy `backend/.env.example` to `backend/.env` and add your `PINECONE_API_KEY` and `GROQ_API_KEY`.")
            else:
                st.success("✨ All systems operational! The platform is running with full RAG vector-search and AI-explanations active.")
                
        else:
            st.error("Backend responded with an error.")
    except Exception as e:
        st.error(f"Could not connect to backend API server at {BACKEND_URL}.")
        st.info("Please start the backend server by running `python backend/run.py` first!")
