import streamlit as st
import pandas as pd
from brain import analyze_message # Import the function we just wrote
from datetime import datetime

# PAGE CONFIGURATION
st.set_page_config(page_title="GeminiDesk", layout="wide")
st.title("🤖 GeminiDesk: AI Customer Manager")

# 1. SETUP LOCAL STORAGE (Session State)
# Since we don't have a database yet, we store chats in browser memory.
if 'conversations' not in st.session_state:
    st.session_state.conversations = []

# SIDEBAR: SIMULATE INCOMING MESSAGES
with st.sidebar:
    st.header("Simulate Customer")
    st.write("Since we aren't connected to Telegram yet, pretend to be a customer here:")
    
    customer_input = st.text_area("Customer Message", "Hi, I am interested in buying a villa in Dubai.")
    if st.button("Send Message"):
        with st.spinner("Gemini is analyzing..."):
            # Call the AI Brain
            analysis = analyze_message(customer_input)
            
            # Save the result to our list
            new_chat = {
                "Time": datetime.now().strftime("%H:%M"),
                "Message": customer_input,
                "Intent": analysis.get("intent", "Unknown"),
                "Sentiment": analysis.get("sentiment", "Neutral"),
                "AI Draft": analysis.get("reply", ""),
                "Score": analysis.get("lead_score", 0)
            }
            st.session_state.conversations.insert(0, new_chat) # Add to top
            st.success("Message Received & Analyzed!")

# MAIN AREA: THE INBOX
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("📥 Unified Inbox")
    if st.session_state.conversations:
        for chat in st.session_state.conversations:
            # Create a card for each message
            with st.expander(f"[{chat['Intent']}] {chat['Message'][:40]}..."):
                st.write(f"**Customer:** {chat['Message']}")
                st.info(f"**AI Draft Reply:** {chat['AI Draft']}")
                st.caption(f"Sentiment: {chat['Sentiment']} | Lead Score: {chat['Score']}")
                
                # Action Buttons for the Agent
                c1, c2 = st.columns(2)
                with c1:
                    if st.button("Approve & Send", key=f"btn_{chat['Time']}"):
                        st.toast("Reply sent to customer!")
                with c2:
                    st.button("Edit Reply", key=f"edit_{chat['Time']}")
    else:
        st.write("No messages yet. Use the sidebar to simulate one!")

with col2:
    st.subheader("📊 Live Analytics")
    if st.session_state.conversations:
        # Convert list to DataFrame for charts
        df = pd.DataFrame(st.session_state.conversations)
        
        st.write("**Sentiment Breakdown**")
        st.bar_chart(df['Sentiment'].value_counts())
        
        st.write("**High Priority Leads (>70)**")
        high_leads = df[df['Score'] > 70]
        if not high_leads.empty:
            st.dataframe(high_leads[['Message', 'Score']])
        else:
            st.write("No hot leads yet.")