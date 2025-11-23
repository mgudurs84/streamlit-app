import streamlit as st
import requests
import json
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="K6 Load Test Trigger",
    page_icon="🚀",
    layout="wide"
)

# Title
st.title("🚀 K6 Load Test Trigger")
st.markdown("Trigger GitHub Actions workflow for k6 load testing")

# Sidebar for GitHub configuration
with st.sidebar:
    st.header("GitHub Configuration")
    
    github_token = st.text_input(
        "GitHub Token",
        type="password",
        help="Your GitHub Personal Access Token with workflow permissions"
    )
    
    st.markdown("---")
    
    repository = st.text_input(
        "Repository",
        value="cvs-health-source-code/cdr-cis-test-image-promotion",
        help="Format: owner/repo"
    )
    
    workflow_file = st.text_input(
        "Workflow File",
        value="load-test.yml",
        help="Name of the workflow file"
    )
    
    ref = st.text_input(
        "Branch/Ref",
        value="master",
        help="Branch to run the workflow on"
    )

# Main form
st.header("Test Configuration")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Basic Parameters")
    
    test_id = st.text_input(
        "Test ID",
        value=f"test-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
        help="Unique identifier for this test run"
    )
    
    stage2_duration = st.text_input(
        "Duration",
        value="5m",
        help="Test duration (e.g., 5m, 1h, 30s)"
    )
    
    stage2_target = st.number_input(
        "Target VUs",
        min_value=1,
        max_value=10000,
        value=100,
        help="Target number of virtual users"
    )
    
    parallelism = st.number_input(
        "Parallelism",
        min_value=1,
        max_value=50,
        value=2,
        help="Number of parallel pods to run"
    )

with col2:
    st.subheader("Target Configuration")
    
    test_url = st.text_input(
        "Test URL",
        value="https://cdr-de-clinical-api.prod.aig.aetna.com/persons/0339445992996658/visits",
        help="Base URL to test against"
    )
    
    # Additional parameters
    with st.expander("Advanced Options"):
        ramp_up_duration = st.text_input(
            "Ramp-up Duration",
            value="30s",
            help="Time to ramp up to target VUs"
        )
        
        ramp_down_duration = st.text_input(
            "Ramp-down Duration",
            value="30s",
            help="Time to ramp down from target VUs"
        )
        
        http_debug = st.selectbox(
            "HTTP Debug",
            options=["none", "full"],
            help="HTTP debugging level"
        )

# Display the payload that will be sent
st.markdown("---")
st.subheader("📋 Payload Preview")

# Build the inputs payload
inputs = {
    "stage2_duration": stage2_duration,
    "stage2_target": str(stage2_target),
    "parallelism": str(parallelism),
    "test_id": test_id,
    "test_url": test_url
}

# Display as formatted JSON
st.json(inputs)

# Build the complete request payload
if repository:
    owner, repo = repository.split('/')
    api_url = f"https://api.github.com/repos/{repository}/actions/workflows/{workflow_file}/dispatches"
    
    st.info(f"**API Endpoint:** `{api_url}`")

# Trigger button
st.markdown("---")

col1, col2, col3 = st.columns([1, 1, 2])

with col1:
    trigger_button = st.button(
        "🚀 Trigger Test",
        type="primary",
        use_container_width=True
    )

with col2:
    if st.button("🔄 Reset Form", use_container_width=True):
        st.rerun()

# Handle trigger
if trigger_button:
    if not github_token:
        st.error("❌ Please provide a GitHub token in the sidebar")
    elif not repository or '/' not in repository:
        st.error("❌ Please provide a valid repository (format: owner/repo)")
    else:
        with st.spinner("Triggering GitHub Actions workflow..."):
            try:
                # Parse repository
                owner, repo = repository.split('/')
                
                # Prepare the API request
                api_url = f"https://api.github.com/repos/{repository}/actions/workflows/{workflow_file}/dispatches"
                
                headers = {
                    "Authorization": f"token {github_token}",
                    "Accept": "application/vnd.github.v3+json",
                    "Content-Type": "application/json"
                }
                
                payload = {
                    "ref": ref,
                    "inputs": inputs
                }
                
                # Make the request
                response = requests.post(
                    api_url,
                    headers=headers,
                    json=payload,
                    timeout=30
                )
                
                if response.status_code == 204:
                    st.success("✅ Workflow triggered successfully!")
                    st.balloons()
                    
                    # Show link to GitHub Actions
                    workflow_url = f"https://github.com/{repository}/actions"
                    st.markdown(f"[View workflow runs on GitHub]({workflow_url})")
                    
                    # Show the request details in an expander
                    with st.expander("📝 Request Details"):
                        st.write("**Request URL:**")
                        st.code(api_url)
                        
                        st.write("**Request Headers:**")
                        display_headers = headers.copy()
                        display_headers["Authorization"] = "token ****"
                        st.json(display_headers)
                        
                        st.write("**Request Body:**")
                        st.json(payload)
                else:
                    st.error(f"❌ Failed to trigger workflow. Status code: {response.status_code}")
                    st.write("**Response:**")
                    st.code(response.text)
                    
            except requests.exceptions.Timeout:
                st.error("❌ Request timed out. Please try again.")
            except requests.exceptions.RequestException as e:
                st.error(f"❌ Request failed: {str(e)}")
            except ValueError as e:
                st.error(f"❌ Invalid repository format: {str(e)}")
            except Exception as e:
                st.error(f"❌ An error occurred: {str(e)}")

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: gray; padding: 20px;'>
        <small>K6 Load Test Trigger UI | GitHub Actions Integration</small>
    </div>
    """,
    unsafe_allow_html=True
)
