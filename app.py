import streamlit as st
import google.generativeai as genai
from dotenv import load_dotenv
from PIL import Image
import os
import json
import random
from datetime import datetime
import base64
from io import BytesIO
import requests
from urllib.parse import quote

# Load API Key
load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# Page Config
st.set_page_config(
    page_title="Fashion Pal AI | Style Assistant",
    page_icon="⚜️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Black & Gold Sophisticated Color Palette
st.markdown("""
    <style>
    /* Main background - Black luxury gradient */
    .stApp {
        background: linear-gradient(135deg, #0A0A0A 0%, #1A1A1A 50%, #0A0A0A 100%);
    }
    
    /* Card styling - Black with gold accent */
    .elegant-card {
        background: #0D0D0D;
        border-radius: 20px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.5);
        border-left: 4px solid #D4AF37;
        transition: transform 0.3s ease;
    }
    
    .inspo-card {
        background: #0D0D0D;
        border-radius: 16px;
        padding: 1rem;
        transition: all 0.3s ease;
        border: 1px solid #2A2A2A;
        height: 100%;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.3);
    }
    
    .inspo-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 12px 28px rgba(212, 175, 55, 0.15);
        border-color: #D4AF37;
    }
    
    .generated-image {
        width: 100%;
        border-radius: 12px;
        margin: 0.5rem 0;
        border: 1px solid #D4AF37;
    }
    
    .section-header {
        font-size: 1.6rem;
        font-weight: 500;
        letter-spacing: 2px;
        margin: 2rem 0 1rem 0;
        color: #D4AF37;
        border-bottom: 2px solid #D4AF37;
        display: inline-block;
        padding-bottom: 0.5rem;
    }
    
    .stButton > button {
        background: #D4AF37;
        color: #0A0A0A;
        border: none;
        padding: 0.6rem 1.5rem;
        border-radius: 30px;
        font-weight: 600;
        letter-spacing: 0.5px;
        transition: all 0.3s ease;
        width: 100%;
    }
    
    .stButton > button:hover {
        background: #FFD700;
        color: #000000;
        transform: translateY(-2px);
        box-shadow: 0 6px 16px rgba(212, 175, 55, 0.4);
    }
    
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0A0A0A 0%, #0D0D0D 100%);
        border-right: 1px solid #D4AF37;
    }
    
    [data-testid="stSidebar"] * {
        color: #E8E8E8 !important;
    }
    
    h1, h2, h3, p, label {
        color: #E8E8E8 !important;
    }
    
    h1 {
        font-weight: 600;
        letter-spacing: 3px;
        text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.5);
    }
    
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stSelectbox > div > div {
        background: #1A1A1A;
        border: 1px solid #D4AF37;
        border-radius: 12px;
        color: #E8E8E8;
    }
    
    .custom-divider {
        height: 1px;
        background: linear-gradient(90deg, transparent, #D4AF37, #FFD700, #D4AF37, transparent);
        margin: 2rem 0;
    }
    
    .feature-bottom {
        background: rgba(13, 13, 13, 0.8);
        backdrop-filter: blur(10px);
        border-radius: 16px;
        padding: 1rem;
        text-align: center;
        border: 1px solid rgba(212, 175, 55, 0.3);
        transition: all 0.3s ease;
    }
    
    .feature-bottom:hover {
        background: rgba(212, 175, 55, 0.1);
        transform: translateY(-3px);
        border-color: #D4AF37;
    }
    
    .makeup-card {
        background: #0D0D0D;
        border-radius: 16px;
        padding: 1rem;
        text-align: center;
        transition: all 0.3s ease;
        border: 1px solid #2A2A2A;
    }
    
    .makeup-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.3);
        border-color: #D4AF37;
    }
    
    .accessory-label {
        color: #D4AF37;
        font-size: 0.75rem;
        letter-spacing: 1px;
        margin-bottom: 0.25rem;
        font-weight: 500;
    }
    
    @keyframes slideIn {
        from { opacity: 0; transform: translateX(-10px); }
        to { opacity: 1; transform: translateX(0); }
    }
    .animate-content {
        animation: slideIn 0.4s ease;
    }
    
    .body-tag {
        background: #D4AF37;
        color: #0A0A0A;
        padding: 0.2rem 0.8rem;
        border-radius: 20px;
        font-size: 0.7rem;
        display: inline-block;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'generated_inspos' not in st.session_state:
    st.session_state.generated_inspos = []
if 'current_output' not in st.session_state:
    st.session_state.current_output = None
if 'gender' not in st.session_state:
    st.session_state.gender = "Women"
if 'previous_gender' not in st.session_state:
    st.session_state.previous_gender = "Women"
if 'generated_images' not in st.session_state:
    st.session_state.generated_images = {}

# Top bar with gender toggle
col_logo, col_toggle, col_space = st.columns([2, 1, 1])

with col_logo:
    st.markdown("""
        <div>
            <h1 style='margin: 0; font-size: 2rem;'>FASHION PAL AI</h1>
            <p style='color: #B8942E; font-style: italic; margin: 0;'>let's crunch your outfit today.</p>
        </div>
    """, unsafe_allow_html=True)

with col_toggle:
    st.markdown("<div style='text-align: right; padding-top: 0.5rem;'>", unsafe_allow_html=True)
    
    col_men, col_women = st.columns(2)
    with col_men:
        if st.button("MEN", key="men_toggle", use_container_width=True):
            st.session_state.previous_gender = st.session_state.gender
            st.session_state.gender = "Men"
            st.rerun()
    
    with col_women:
        if st.button("WOMEN", key="women_toggle", use_container_width=True):
            st.session_state.previous_gender = st.session_state.gender
            st.session_state.gender = "Women"
            st.rerun()
    
    st.markdown(f"<p style='text-align: center; color: #D4AF37; font-size: 0.7rem; margin-top: 0.25rem;'>✦ {st.session_state.gender} SECTION ✦</p>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

st.markdown("<div class='custom-divider'></div>", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("<div style='text-align: center; padding: 1rem 0;'>", unsafe_allow_html=True)
    st.markdown("<h3 style='color: #D4AF37;'>STYLE STUDIO</h3>")
    st.markdown("</div>", unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Body Type Selection
    st.markdown("<p class='accessory-label'>BODY TYPE</p>", unsafe_allow_html=True)
    if st.session_state.gender == "Women":
        body_type = st.selectbox("body_type_women", 
            ["Hourglass", "Pear", "Apple", "Rectangle", "Curvy", "Inverted Triangle"], 
            label_visibility="collapsed")
    else:
        body_type = st.selectbox("body_type_men", 
            ["Athletic", "Slim", "Broad Shoulders", "Curvy", "Stocky", "Tall & Lean"], 
            label_visibility="collapsed")
    
    st.markdown("---")
    
    if st.session_state.gender == "Women":
        st.markdown("<p class='accessory-label'>HANDBAGS</p>", unsafe_allow_html=True)
        bag = st.selectbox("bag_women", ["None", "Tote Bag", "Crossbody", "Clutch", "Shoulder Bag", "Bucket Bag"], label_visibility="collapsed")
        
        st.markdown("<p class='accessory-label'>FOOTWEAR</p>", unsafe_allow_html=True)
        shoes = st.selectbox("shoes_women", ["None", "Heels", "Loafers", "Sneakers", "Boots", "Flats", "Sandals"], label_visibility="collapsed")
        
        st.markdown("<p class='accessory-label'>JEWELRY</p>", unsafe_allow_html=True)
        jewelry = st.selectbox("jewelry_women", ["None", "Gold Set", "Silver Set", "Pearl Set", "Statement Necklace", "Diamond Studs"], label_visibility="collapsed")
        
        st.markdown("<p class='accessory-label'>OUTERWEAR</p>", unsafe_allow_html=True)
        outerwear = st.selectbox("outerwear_women", ["None", "Blazer", "Leather Jacket", "Wool Coat", "Cardigan", "Denim Jacket"], label_visibility="collapsed")
    
    else:
        st.markdown("<p class='accessory-label'>WALLETS & BELTS</p>", unsafe_allow_html=True)
        bag = st.selectbox("bag_men", ["None", "Leather Wallet", "Card Holder", "Belt", "Money Clip", "Messenger Bag"], label_visibility="collapsed")
        
        st.markdown("<p class='accessory-label'>FOOTWEAR</p>", unsafe_allow_html=True)
        shoes = st.selectbox("shoes_men", ["None", "Oxford Shoes", "Loafers", "Sneakers", "Chelsea Boots", "Derby Shoes"], label_visibility="collapsed")
        
        st.markdown("<p class='accessory-label'>WATCHES & ACCESSORIES</p>", unsafe_allow_html=True)
        jewelry = st.selectbox("jewelry_men", ["None", "Luxury Watch", "Leather Strap Watch", "Cufflinks", "Tie Bar", "Sunglasses"], label_visibility="collapsed")
        
        st.markdown("<p class='accessory-label'>OUTERWEAR</p>", unsafe_allow_html=True)
        outerwear = st.selectbox("outerwear_men", ["None", "Blazer", "Leather Jacket", "Overcoat", "Bomber Jacket", "Trench Coat"], label_visibility="collapsed")
    
    st.markdown("---")
    st.caption("fashion pal ai | style assistant")

# Main Content Area
if st.session_state.gender != st.session_state.previous_gender:
    st.markdown("<div class='animate-content'>", unsafe_allow_html=True)

st.markdown("<div class='custom-divider'></div>", unsafe_allow_html=True)

# Input Section
st.markdown("<p class='section-header'>CREATE YOUR LOOK</p>", unsafe_allow_html=True)

col_text, col_upload = st.columns([2, 1])

with col_text:
    user_query = st.text_area(
        "Describe your outfit",
        placeholder=f"Example: {st.session_state.gender.lower()} wearing a crisp white shirt with tailored trousers...",
        height=100,
        label_visibility="collapsed"
    )

with col_upload:
    uploaded_file = st.file_uploader(
        "Or upload your outfit image",
        type=["jpg", "jpeg", "png"],
        label_visibility="collapsed",
        help="Upload a photo of your current outfit"
    )
    
    uploaded_image_obj = None
    if uploaded_file is not None:
        uploaded_image_obj = Image.open(uploaded_file)
        st.image(uploaded_image_obj, use_container_width=True)

col_occasion, col_body_show, col_action = st.columns([2, 1, 1])

with col_occasion:
    if st.session_state.gender == "Women":
        occasion = st.selectbox(
            "occasion_women",
            ["College", "Casual Outing", "Date Night", "Office", "Wedding", "Party", "Brunch", "Travel"],
            label_visibility="collapsed"
        )
    else:
        occasion = st.selectbox(
            "occasion_men",
            ["College", "Casual Meetup", "Date Night", "Business Meeting", "Wedding", "Party", "Brunch", "Travel"],
            label_visibility="collapsed"
        )

with col_body_show:
    st.markdown(f"<div style='margin-top: 1.8rem;'><span class='body-tag'>BODY: {body_type.upper()}</span></div>", unsafe_allow_html=True)

with col_action:
    st.markdown("<div style='margin-top: 0.5rem;'></div>", unsafe_allow_html=True)
    generate_btn = st.button("STYLE", use_container_width=True)

# Generate Function with ACTUAL Image Generation using Pollinations API
if generate_btn and (user_query or uploaded_file):
    with st.spinner("Creating your personalized style inspirations with images..."):
        
        # Build the base prompt
        if uploaded_file and user_query:
            base_prompt = f"""
            {user_query}
            Occasion: {occasion}
            Gender: {st.session_state.gender}
            Body type: {body_type}
            Accessories: Bag: {bag}, Shoes: {shoes}, Jewelry: {jewelry}, Outerwear: {outerwear}
            """
        elif uploaded_file:
            base_prompt = f"""
            Based on the uploaded outfit, create an enhanced stylish version for {occasion}.
            Gender: {st.session_state.gender}, Body type: {body_type}
            Add accessories: Bag: {bag}, Shoes: {shoes}, Jewelry: {jewelry}, Outerwear: {outerwear}
            """
        else:
            base_prompt = f"""
            {user_query}
            Occasion: {occasion}
            Gender: {st.session_state.gender}
            Body type: {body_type}
            Accessories: Bag: {bag}, Shoes: {shoes}, Jewelry: {jewelry}, Outerwear: {outerwear}
            """
        
        # Get styling analysis from Gemini
        analysis_prompt = f"""
        You are a fashion stylist. Based on: {base_prompt}
        
        Generate EXACTLY 3 different styling descriptions for fashion images.
        For each, provide:
        1. Title (2-3 words)
        2. Detailed visual description for image generation
        3. 3 styling tips for {body_type} body type
        4. Score out of 10
        
        Format as JSON array.
        """
        
        if uploaded_image_obj:
            analysis_response = genai.GenerativeModel("gemini-2.5-flash").generate_content([analysis_prompt, uploaded_image_obj])
        else:
            analysis_response = genai.GenerativeModel("gemini-2.5-flash").generate_content(analysis_prompt)
        
        # Parse the analysis
        try:
            response_text = analysis_response.text
            start_idx = response_text.find('[')
            end_idx = response_text.rfind(']') + 1
            if start_idx != -1 and end_idx != 0:
                json_str = response_text[start_idx:end_idx]
                inspirations = json.loads(json_str)
            else:
                inspirations = [
                    {"title": f"{occasion} Elegance", "visual_description": f"Stylish {st.session_state.gender} look for {occasion}", "tips": ["Perfect fit", "Balance proportions", "Add signature accessory"], "score": 8},
                    {"title": f"{occasion} Modern", "visual_description": f"Contemporary {st.session_state.gender} styling", "tips": ["Current trends", "Statement piece", "Confidence"], "score": 7},
                    {"title": f"{occasion} Classic", "visual_description": f"Timeless {st.session_state.gender} outfit", "tips": ["Quality fabrics", "Neutral palette", "Tailored fit"], "score": 9}
                ]
        except:
            inspirations = [
                {"title": f"{occasion} Chic", "visual_description": f"Beautiful {st.session_state.gender} look for {occasion}", "tips": ["Wear confidence", "Add your style", "Own the look"], "score": 8},
                {"title": f"{occasion} Trend", "visual_description": f"Fashion-forward styling for {occasion}", "tips": ["Mix textures", "Layer well", "Accessorize"], "score": 7},
                {"title": f"{occasion} Signature", "visual_description": f"Personal style statement for {occasion}", "tips": ["Be authentic", "Comfort first", "Details matter"], "score": 8}
            ]
        
        # Generate ACTUAL images using Pollinations API
        generated_images_list = []
        
        for idx, inspo in enumerate(inspirations[:3]):
            image_prompt = f"""
            Professional fashion editorial photography.
            
            {inspo.get('visual_description', base_prompt)}
            
            Occasion: {occasion}
            Gender: {st.session_state.gender}
            Body Type: {body_type}
            
            Luxury fashion magazine photoshoot.
            Full body shot.
            Premium styling.
            Studio lighting.
            Ultra realistic.
            High fashion.
            """
            
            try:
                encoded_prompt = quote(image_prompt)
                
                image_url = (
                    f"https://image.pollinations.ai/prompt/"
                    f"{encoded_prompt}?width=1024&height=1024"
                )
                
                response = requests.get(
                    image_url,
                    timeout=60
                )
                
                if response.status_code == 200:
                    img = Image.open(
                        BytesIO(response.content)
                    )
                    generated_images_list.append(img)
                else:
                    img = Image.new(
                        "RGB",
                        (1024, 1024),
                        color="#1A1A1A"
                    )
                    generated_images_list.append(img)
                    
            except Exception as e:
                st.error(f"Image generation failed: {e}")
                img = Image.new(
                    "RGB",
                    (1024, 1024),
                    color="#1A1A1A"
                )
                generated_images_list.append(img)
        
        st.session_state.current_output = {
            'query': user_query or "uploaded image",
            'occasion': occasion,
            'inspirations': inspirations,
            'generated_images': generated_images_list,
            'accessories': {'bag': bag, 'shoes': shoes, 'jewelry': jewelry},
            'body_type': body_type
        }
        st.session_state.generated_inspos.append(st.session_state.current_output)

# Display Results with ACTUAL Images
if st.session_state.current_output and st.session_state.current_output.get('generated_images'):
    st.markdown("<div class='custom-divider'></div>", unsafe_allow_html=True)
    st.markdown(f"<p class='section-header'>YOUR {st.session_state.current_output['occasion'].upper()} INSPIRATIONS</p>", unsafe_allow_html=True)
    
    inspos = st.session_state.current_output['inspirations']
    images = st.session_state.current_output['generated_images']
    
    # Display 3 inspirations in columns with actual images
    cols = st.columns(3)
    for idx, inspo in enumerate(inspos[:3]):
        with cols[idx]:
            score = inspo.get('score', random.randint(7, 9))
            title = inspo.get('title', f'Look {idx+1}')
            
            # Display the generated image
            if idx < len(images):
                st.image(images[idx], caption=title, use_container_width=True)
            else:
                # Fallback if image not available
                st.markdown(f"""
                <div style='background: linear-gradient(135deg, #1A1A1A 0%, #2A2A2A 100%); height: 200px; border-radius: 12px; margin: 0.5rem 0; display: flex; align-items: center; justify-content: center;'>
                    <p style='color: #D4AF37; text-align: center;'>✨ {title} ✨</p>
                </div>
                """, unsafe_allow_html=True)
            
            st.markdown(f"<span style='background: #D4AF37; color: #0A0A0A; padding: 0.2rem 0.5rem; border-radius: 20px; font-size: 0.7rem; font-weight: bold;'>Score: {score}/10</span>", unsafe_allow_html=True)
            
            # Styling tips
            st.markdown(f"""
            <div class='inspo-text' style='margin-top: 0.5rem;'>
                <p style='color: #D4AF37; font-weight: 600; margin-bottom: 0.5rem;'>✨ TIPS FOR {st.session_state.current_output.get('body_type', 'YOU').upper()}</p>
            """, unsafe_allow_html=True)
            
            for tip in inspo.get('tips', [])[:3]:
                st.markdown(f"<p style='color: #E8E8E8; font-size: 0.75rem; margin: 0.25rem 0;'>✦ {tip}</p>", unsafe_allow_html=True)
            
            st.markdown("</div>", unsafe_allow_html=True)
            
            # Action buttons
            col_add1, col_add2 = st.columns(2)
            with col_add1:
                accessory_name = bag.split()[0] if bag != 'None' else ('Belt' if st.session_state.gender == "Men" else 'Bag')
                if st.button(f"Add {accessory_name}", key=f"acc_{idx}"):
                    st.success(f"✨ Added {bag if bag != 'None' else accessory_name}")
            with col_add2:
                shoe_name = shoes.split()[0] if shoes != 'None' else 'Shoes'
                if st.button(f"Add {shoe_name}", key=f"shoe_{idx}"):
                    st.success(f"✨ Added {shoes if shoes != 'None' else shoe_name}")

# Enhance Your Look Section
st.markdown("<div class='custom-divider'></div>", unsafe_allow_html=True)
st.markdown("<p class='section-header'>ENHANCE YOUR LOOK</p>", unsafe_allow_html=True)

col_makeup, col_tip, col_guide = st.columns(3)

with col_makeup:
    st.markdown("""
    <div class='makeup-card'>
        <h3 style='color: #D4AF37; font-size: 1rem; margin-bottom: 0.5rem;'>✨ STYLE REFINEMENT</h3>
        <p style='color: #B8942E; font-size: 0.75rem;'>Personalized for your body type</p>
    </div>
    """, unsafe_allow_html=True)
    
    if st.button("Get Style Tips", key="style_tips_btn", use_container_width=True):
        tip_prompt = f"Provide 3 specific styling tips for {st.session_state.gender} with {body_type} body type for {occasion}. For curvy: mention keeping pallu/open jacket, waist definition."
        tip_response = genai.GenerativeModel("gemini-2.5-flash").generate_content(tip_prompt)
        st.info(tip_response.text[:350])

with col_tip:
    st.markdown("""
    <div class='makeup-card'>
        <h3 style='color: #D4AF37; font-size: 1rem; margin-bottom: 0.5rem;'>💡 STYLE WISDOM</h3>
        <p style='color: #B8942E; font-size: 0.75rem;'>Quick fashion insight</p>
    </div>
    """, unsafe_allow_html=True)
    
    body_specific_tips = {
        "Curvy": "Keep pallu/open front to create vertical line",
        "Hourglass": "Cinch waist to highlight your silhouette",
        "Pear": "Balance with volume on top",
        "Apple": "Create waist definition with belts",
        "Rectangle": "Add shape with peplum or belts",
        "Athletic": "Soften shoulders with draping"
    }
    
    specific_tip = body_specific_tips.get(body_type, "Confidence is your best accessory")
    
    if st.button("Get Daily Tip", key="tip_btn", use_container_width=True):
        st.info(f"✨ {specific_tip}")

with col_guide:
    st.markdown("""
    <div class='makeup-card'>
        <h3 style='color: #D4AF37; font-size: 1rem; margin-bottom: 0.5rem;'>📏 BODY TYPE GUIDE</h3>
        <p style='color: #B8942E; font-size: 0.75rem;'>Perfect your silhouette</p>
    </div>
    """, unsafe_allow_html=True)
    
    if st.button("Get Fit Advice", key="fit_guide_btn", use_container_width=True):
        fit_prompt = f"Give 2 specific fit recommendations for {body_type} body type."
        fit_response = genai.GenerativeModel("gemini-2.5-flash").generate_content(fit_prompt)
        st.info(fit_response.text[:200])

# Bottom Cards
st.markdown("<div class='custom-divider'></div>", unsafe_allow_html=True)

col_card1, col_card2, col_card3, col_card4 = st.columns(4)

cards_data = [
    ("👔", "Wardrobe Essentials", "10 pieces every closet needs"),
    ("🎨", "Color Guide", "Find your perfect palette"),
    ("🔄", "Mix & Match", "Create 20+ looks from 5 pieces"),
    ("🌟", "Trend Forecast", "What's in right now")
]

for idx, (icon, title, desc) in enumerate(cards_data):
    with [col_card1, col_card2, col_card3, col_card4][idx]:
        st.markdown(f"""
        <div class='feature-bottom'>
            <h1 style='font-size: 2rem; margin: 0;'>{icon}</h1>
            <h4 style='margin: 0.5rem 0; font-size: 0.85rem; color: #D4AF37;'>{title}</h4>
            <p style='font-size: 0.65rem; color: #B8942E;'>{desc}</p>
        </div>
        """, unsafe_allow_html=True)

# History Section
if len(st.session_state.generated_inspos) > 1:
    st.markdown("<div class='custom-divider'></div>", unsafe_allow_html=True)
    st.markdown("<p class='section-header'>RECENT LOOKS</p>", unsafe_allow_html=True)
    
    history_cols = st.columns(3)
    for idx, past in enumerate(st.session_state.generated_inspos[-3:]):
        with history_cols[idx]:
            st.markdown(f"""
            <div class='inspo-card' style='padding: 0.75rem; text-align: center;'>
                <p style='color: #D4AF37; font-size: 0.7rem; letter-spacing: 1px; font-weight: bold;'>{past['occasion'].upper()}</p>
                <p style='color: #B8942E; font-size: 0.7rem;'>Body: {past.get('body_type', 'N/A')}</p>
            </div>
            """, unsafe_allow_html=True)
            if st.button(f"View Again", key=f"history_review_{idx}"):
                st.session_state.current_output = past
                st.rerun()

if st.session_state.gender != st.session_state.previous_gender:
    st.markdown("</div>", unsafe_allow_html=True)
    st.session_state.previous_gender = st.session_state.gender

# Footer
st.markdown("<div class='custom-divider'></div>", unsafe_allow_html=True)
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    st.markdown("""
    <div style='text-align: center; padding: 1rem 0;'>
        <p style='color: #B8942E; font-size: 0.7rem; letter-spacing: 2px;'>FASHION PAL AI — YOUR PERSONAL STYLE ASSISTANT</p>
        <p style='color: #8A8A8A; font-size: 0.65rem;'>Powered by Generative AI</p>
    </div>
    """, unsafe_allow_html=True)