import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
import hashlib
import json
import os
import qrcode
import io
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

st.set_page_config(
    page_title="URL Shortener",
    page_icon="🔗",
    layout="wide"
)

st.title("🔗 URL Shortener with Analytics")
st.markdown("Shorten links, generate QR codes "
            "and track clicks with detailed analytics.")
st.markdown("---")

# Data persistence
DATA_FILE = "urls.json"

def load_urls():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_urls(data):
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=2)

def shorten_url(url):
    return hashlib.md5(
        url.encode()).hexdigest()[:7]

def generate_qr(url):
    qr = qrcode.QRCode(
        version=1,
        error_correction=
            qrcode.constants.ERROR_CORRECT_L,
        box_size=8,
        border=2
    )
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(
        fill_color="black",
        back_color="white"
    )
    buf = io.BytesIO()
    img.save(buf, format='PNG')
    buf.seek(0)
    return buf

# Session state
if 'urls' not in st.session_state:
    st.session_state.urls = load_urls()

# Simulate some existing data
if not st.session_state.urls:
    base_date = datetime.now() - \
        timedelta(days=30)
    sample_urls = {
        "abc1234": {
            "original":   "https://github.com/Rasdel7",
            "short_code": "abc1234",
            "created":    str(base_date),
            "title":      "My GitHub Profile",
            "clicks":     [],
            "tags":       ["portfolio", "github"]
        },
        "def5678": {
            "original":   "https://linkedin.com/in/jyotiraditya-biswal-a66017368",
            "short_code": "def5678",
            "created":    str(base_date +
                             timedelta(days=5)),
            "title":      "LinkedIn Profile",
            "clicks":     [],
            "tags":       ["portfolio", "linkedin"]
        }
    }

    # Simulate click history
    devices    = ['Mobile', 'Desktop',
                  'Tablet']
    browsers   = ['Chrome', 'Safari',
                  'Firefox', 'Edge']
    countries  = ['India', 'USA', 'UK',
                  'Germany', 'Singapore',
                  'Australia']
    ref_sources = ['Direct', 'Twitter',
                   'LinkedIn', 'WhatsApp',
                   'Email', 'Instagram']

    for code in sample_urls:
        n_clicks = np.random.randint(50, 200)
        clicks   = []
        for i in range(n_clicks):
            click_date = base_date + \
                timedelta(
                    days=np.random.randint(0, 30),
                    hours=np.random.randint(0, 24)
                )
            clicks.append({
                'timestamp': str(click_date),
                'device':    np.random.choice(
                    devices,
                    p=[0.6, 0.35, 0.05]),
                'browser':   np.random.choice(
                    browsers,
                    p=[0.55, 0.2, 0.15, 0.1]),
                'country':   np.random.choice(
                    countries,
                    p=[0.5, 0.2, 0.1,
                       0.08, 0.07, 0.05]),
                'referrer':  np.random.choice(
                    ref_sources,
                    p=[0.25, 0.2, 0.2,
                       0.2, 0.1, 0.05])
            })
        sample_urls[code]['clicks'] = clicks

    st.session_state.urls = sample_urls
    save_urls(sample_urls)

# Tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "✂️ Shorten URL",
    "📊 Analytics",
    "🔗 My Links",
    "📱 QR Generator",
    "📈 Overview"
])

# Tab 1 — Shorten
with tab1:
    st.markdown("### ✂️ Shorten a URL")

    col1, col2 = st.columns([2, 1])

    with col1:
        long_url = st.text_input(
            "Enter long URL:",
            placeholder=
                "https://your-very-long-url.com/..."
        )
        link_title = st.text_input(
            "Link title (optional):",
            placeholder="My awesome link"
        )
        custom_code = st.text_input(
            "Custom short code (optional):",
            placeholder="my-link",
            max_chars=15
        )
        tags_input = st.text_input(
            "Tags (comma separated):",
            placeholder="portfolio, social, work"
        )

        if st.button("✂️ Shorten URL",
                     type="primary"):
            if long_url.strip():
                # Validate URL
                if not long_url.startswith(
                    ('http://', 'https://')
                ):
                    long_url = 'https://' + \
                        long_url

                # Generate code
                if custom_code.strip():
                    code = custom_code.strip()\
                        .replace(' ', '-')
                else:
                    code = shorten_url(long_url)

                # Check if exists
                if code in \
                        st.session_state.urls:
                    existing = \
                        st.session_state\
                        .urls[code]
                    if existing['original'] \
                            != long_url:
                        code = code + \
                            hashlib.md5(
                                str(datetime.now())
                                .encode()
                            ).hexdigest()[:3]

                # Save
                tags = [
                    t.strip()
                    for t in
                    tags_input.split(',')
                    if t.strip()
                ]
                st.session_state.urls[code] = {
                    'original':   long_url,
                    'short_code': code,
                    'created':
                        str(datetime.now()),
                    'title':
                        link_title or long_url[:50],
                    'clicks':     [],
                    'tags':       tags
                }
                save_urls(st.session_state.urls)

                short_url = (
                    f"rasdel.link/{code}")

                st.success(
                    "✅ URL shortened!")
                st.markdown(
                    f"### 🔗 Short URL")
                st.code(short_url)

                c1, c2, c3 = st.columns(3)
                c1.metric("Short Code", code)
                c2.metric(
                    "Original Length",
                    f"{len(long_url)} chars")
                c3.metric(
                    "Shortened to",
                    f"{len(short_url)} chars")

                # Auto QR
                st.markdown("#### 📱 QR Code")
                qr_buf = generate_qr(long_url)
                st.image(qr_buf, width=200)
                st.download_button(
                    "⬇️ Download QR Code",
                    qr_buf,
                    f"qr_{code}.png",
                    "image/png"
                )
            else:
                st.warning(
                    "Please enter a URL!")

    with col2:
        st.markdown("### 💡 Tips")
        st.info("""
        **Custom codes:**
        Create memorable links like
        `rasdel.link/github` instead
        of random characters.

        **Tags:**
        Organize your links by adding
        tags like `portfolio`, `work`,
        `social`.

        **Analytics:**
        Every click is tracked with
        device, browser, country and
        referrer source.
        """)

        st.markdown("### 📊 Quick Stats")
        total_links  = len(
            st.session_state.urls)
        total_clicks = sum(
            len(v['clicks'])
            for v in
            st.session_state.urls.values()
        )
        st.metric("Total Links",   total_links)
        st.metric("Total Clicks",  total_clicks)
        st.metric("Avg CTR",
                  f"{total_clicks / max(total_links, 1):.0f} clicks/link")

# Tab 2 — Analytics
with tab2:
    st.markdown("### 📊 Link Analytics")

    if not st.session_state.urls:
        st.info("Create some links first!")
    else:
        # Select link
        link_options = {
            f"{v['title'][:40]} "
            f"({k})": k
            for k, v in
            st.session_state.urls.items()
        }
        selected_link = st.selectbox(
            "Select link to analyze:",
            list(link_options.keys())
        )
        link_code = link_options[selected_link]
        link_data = st.session_state\
            .urls[link_code]
        clicks    = link_data['clicks']

        if not clicks:
            st.warning(
                "No clicks yet for this link!")
        else:
            click_df = pd.DataFrame(clicks)
            click_df['timestamp'] = \
                pd.to_datetime(
                    click_df['timestamp'])
            click_df['date'] = \
                click_df['timestamp'].dt.date
            click_df['hour'] = \
                click_df['timestamp'].dt.hour

            # KPIs
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Total Clicks",
                      len(clicks))
            c2.metric("Unique Days",
                      click_df['date'].nunique())
            c3.metric("Top Device",
                      click_df['device']
                      .mode()[0])
            c4.metric("Top Country",
                      click_df['country']
                      .mode()[0])

            st.markdown("---")
            col1, col2 = st.columns(2)

            with col1:
                # Daily clicks
                daily = click_df.groupby(
                    'date').size()\
                    .reset_index(name='clicks')
                fig = px.area(
                    daily,
                    x='date', y='clicks',
                    title='Daily Click Trend',
                    color_discrete_sequence=
                        ['#3498db']
                )
                fig.update_layout(
                    height=300,
                    template='plotly_white'
                )
                st.plotly_chart(
                    fig,
                    use_container_width=True)

            with col2:
                # Device breakdown
                device_counts = \
                    click_df['device']\
                    .value_counts()
                fig2 = px.pie(
                    values=device_counts.values,
                    names=device_counts.index,
                    title='Clicks by Device',
                    color_discrete_map={
                        'Mobile':  '#3498db',
                        'Desktop': '#2ecc71',
                        'Tablet':  '#f39c12'
                    }
                )
                fig2.update_layout(height=300)
                st.plotly_chart(
                    fig2,
                    use_container_width=True)

            col3, col4 = st.columns(2)

            with col3:
                # Country clicks
                country_counts = \
                    click_df['country']\
                    .value_counts()
                fig3 = px.bar(
                    x=country_counts.values,
                    y=country_counts.index,
                    orientation='h',
                    title='Clicks by Country',
                    color=country_counts.values,
                    color_continuous_scale=
                        'Blues'
                )
                fig3.update_layout(
                    height=300,
                    template='plotly_white'
                )
                st.plotly_chart(
                    fig3,
                    use_container_width=True)

            with col4:
                # Referrer sources
                ref_counts = \
                    click_df['referrer']\
                    .value_counts()
                fig4 = px.bar(
                    x=ref_counts.index,
                    y=ref_counts.values,
                    title='Traffic Sources',
                    color=ref_counts.values,
                    color_continuous_scale=
                        'Greens'
                )
                fig4.update_layout(
                    height=300,
                    template='plotly_white'
                )
                st.plotly_chart(
                    fig4,
                    use_container_width=True)

            # Hourly heatmap
            st.markdown(
                "#### ⏰ Click Time Pattern")
            hourly = click_df.groupby(
                'hour').size()
            fig5   = px.bar(
                x=hourly.index,
                y=hourly.values,
                title='Clicks by Hour of Day',
                color=hourly.values,
                color_continuous_scale='Purples'
            )
            fig5.update_layout(
                height=280,
                template='plotly_white',
                xaxis_title='Hour',
                yaxis_title='Clicks'
            )
            st.plotly_chart(
                fig5,
                use_container_width=True)

            # Browser breakdown
            browser_counts = \
                click_df['browser']\
                .value_counts()
            col5, col6 = st.columns(2)
            with col5:
                fig6 = px.pie(
                    values=browser_counts.values,
                    names=browser_counts.index,
                    title='Browser Distribution',
                    color_discrete_sequence=
                        px.colors.qualitative.Set3
                )
                fig6.update_layout(height=300)
                st.plotly_chart(
                    fig6,
                    use_container_width=True)

            with col6:
                # Export
                st.markdown(
                    "#### ⬇️ Export Data")
                export_df = click_df[[
                    'timestamp', 'device',
                    'browser', 'country',
                    'referrer'
                ]]
                st.download_button(
                    "⬇️ Download Click Data",
                    export_df.to_csv(
                        index=False),
                    f"clicks_{link_code}.csv",
                    "text/csv"
                )

                st.markdown(
                    "#### 📋 Recent Clicks")
                recent = click_df\
                    .sort_values(
                        'timestamp',
                        ascending=False
                    ).head(10)
                st.dataframe(
                    recent[[
                        'timestamp', 'device',
                        'country', 'referrer'
                    ]],
                    use_container_width=True,
                    hide_index=True)

# Tab 3 — My Links
with tab3:
    st.markdown("### 🔗 All My Links")

    if not st.session_state.urls:
        st.info("No links created yet!")
    else:
        # Search and filter
        col1, col2 = st.columns(2)
        with col1:
            search = st.text_input(
                "🔍 Search links:",
                placeholder="Search by title or URL"
            )
        with col2:
            all_tags = []
            for v in st.session_state\
                    .urls.values():
                all_tags.extend(v.get(
                    'tags', []))
            unique_tags = list(set(all_tags))
            tag_filter  = st.multiselect(
                "Filter by tag:",
                unique_tags
            )

        rows = []
        for code, data in \
                st.session_state.urls.items():
            title  = data['title']
            clicks = len(data['clicks'])
            created = data['created'][:10]

            if search and search.lower() \
                    not in title.lower() and \
                    search.lower() not in \
                    data['original'].lower():
                continue

            if tag_filter and not any(
                t in data.get('tags', [])
                for t in tag_filter
            ):
                continue

            rows.append({
                'Title':     title[:40],
                'Short URL': f"rasdel.link/{code}",
                'Clicks':    clicks,
                'Created':   created,
                'Tags':      ', '.join(
                    data.get('tags', []))
            })

        if rows:
            links_df = pd.DataFrame(rows)\
                .sort_values('Clicks',
                             ascending=False)
            st.dataframe(
                links_df,
                use_container_width=True,
                hide_index=True)

            csv = links_df.to_csv(index=False)
            st.download_button(
                "⬇️ Export All Links",
                csv,
                "my_links.csv",
                "text/csv"
            )
        else:
            st.warning(
                "No links match your search.")

        # Delete a link
        st.markdown("---")
        st.markdown("#### 🗑️ Delete a Link")
        del_options = {
            f"{v['title'][:30]} ({k})": k
            for k, v in
            st.session_state.urls.items()
        }
        to_delete = st.selectbox(
            "Select link to delete:",
            ['None'] +
            list(del_options.keys())
        )
        if st.button("🗑️ Delete Link",
                     type="secondary"):
            if to_delete != 'None':
                code_to_del = \
                    del_options[to_delete]
                del st.session_state\
                    .urls[code_to_del]
                save_urls(
                    st.session_state.urls)
                st.success("Link deleted!")
                st.rerun()

# Tab 4 — QR Generator
with tab4:
    st.markdown(
        "### 📱 QR Code Generator")

    col1, col2 = st.columns(2)

    with col1:
        qr_url = st.text_input(
            "URL or text for QR code:",
            placeholder=
                "https://github.com/Rasdel7"
        )
        qr_label = st.text_input(
            "Label (for filename):",
            value="my_qr"
        )

        qr_size = st.slider(
            "QR Size:", 4, 15, 8)
        qr_border = st.slider(
            "Border:", 1, 6, 2)

        qr_fill   = st.color_picker(
            "QR Color:", "#000000")
        qr_back   = st.color_picker(
            "Background:", "#FFFFFF")

        if st.button("📱 Generate QR",
                     type="primary"):
            if qr_url.strip():
                qr = qrcode.QRCode(
                    version=1,
                    error_correction=
                        qrcode.constants
                        .ERROR_CORRECT_M,
                    box_size=qr_size,
                    border=qr_border
                )
                qr.add_data(qr_url)
                qr.make(fit=True)

                img = qr.make_image(
                    fill_color=qr_fill,
                    back_color=qr_back
                )
                buf = io.BytesIO()
                img.save(buf, format='PNG')
                buf.seek(0)

                st.image(buf, width=300)
                st.download_button(
                    "⬇️ Download QR Code",
                    buf,
                    f"{qr_label}.png",
                    "image/png"
                )

    with col2:
        st.markdown("### 💡 QR Code Uses")
        uses = [
            ("📲", "Share GitHub profile"),
            ("💼", "Business card QR"),
            ("🌐", "Portfolio website"),
            ("📊", "Deployed Streamlit apps"),
            ("📋", "Resume link"),
            ("🎯", "LinkedIn profile"),
        ]
        for emoji, use in uses:
            st.markdown(f"{emoji} {use}")

        st.markdown("---")
        st.markdown("### 📐 QR Settings Guide")
        st.info("""
        **Size:** Larger = easier to scan
        from a distance

        **Error Correction:**
        M (Medium) = 15% damage tolerance

        **Border:** White space around QR
        — never go below 1

        **Colors:** Dark fill on light
        background works best
        """)

        # Batch QR for your profiles
        st.markdown(
            "### 🚀 Quick QR for Your Profiles")
        profile_urls = {
            "GitHub":   "https://github.com/Rasdel7",
            "LinkedIn": "https://linkedin.com/in/jyotiraditya-biswal-a66017368",
        }

        for platform, url in \
                profile_urls.items():
            if st.button(
                f"Generate {platform} QR",
                key=f"qr_{platform}"
            ):
                qr_auto = qrcode.QRCode(
                    box_size=8, border=2)
                qr_auto.add_data(url)
                qr_auto.make(fit=True)
                img_auto = qr_auto.make_image(
                    fill_color="black",
                    back_color="white"
                )
                buf_auto = io.BytesIO()
                img_auto.save(buf_auto,
                              format='PNG')
                buf_auto.seek(0)
                st.image(buf_auto, width=200)
                st.download_button(
                    f"⬇️ {platform} QR",
                    buf_auto,
                    f"{platform}_QR.png",
                    "image/png",
                    key=f"dl_{platform}"
                )

# Tab 5 — Overview
with tab5:
    st.markdown(
        "### 📈 Portfolio Overview")

    if not st.session_state.urls:
        st.info("Create some links first!")
    else:
        all_clicks = []
        for code, data in \
                st.session_state.urls.items():
            for click in data['clicks']:
                all_clicks.append({
                    **click,
                    'link': data['title'][:30],
                    'code': code
                })

        if all_clicks:
            all_df = pd.DataFrame(all_clicks)
            all_df['timestamp'] = \
                pd.to_datetime(
                    all_df['timestamp'])
            all_df['date'] = \
                all_df['timestamp'].dt.date

            # Overview KPIs
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Total Links",
                      len(st.session_state.urls))
            c2.metric("Total Clicks",
                      len(all_df))
            c3.metric("Top Country",
                      all_df['country']
                      .mode()[0])
            c4.metric("Top Referrer",
                      all_df['referrer']
                      .mode()[0])

            col1, col2 = st.columns(2)

            with col1:
                # Clicks per link
                link_clicks = all_df\
                    .groupby('link')\
                    .size()\
                    .sort_values(
                        ascending=False)
                fig7 = px.bar(
                    x=link_clicks.values,
                    y=link_clicks.index,
                    orientation='h',
                    title='Clicks per Link',
                    color=link_clicks.values,
                    color_continuous_scale=
                        'Blues'
                )
                fig7.update_layout(
                    height=300,
                    template='plotly_white'
                )
                st.plotly_chart(
                    fig7,
                    use_container_width=True)

            with col2:
                # Daily overview
                daily_all = all_df\
                    .groupby('date')\
                    .size()\
                    .reset_index(name='clicks')
                fig8 = px.line(
                    daily_all,
                    x='date', y='clicks',
                    title='Overall Daily Clicks',
                    markers=True,
                    color_discrete_sequence=
                        ['#2ecc71']
                )
                fig8.update_layout(
                    height=300,
                    template='plotly_white'
                )
                st.plotly_chart(
                    fig8,
                    use_container_width=True)

            # Global overview
            col3, col4 = st.columns(2)

            with col3:
                country_all = all_df[
                    'country'].value_counts()
                fig9 = px.pie(
                    values=country_all.values,
                    names=country_all.index,
                    title='Global Audience',
                    color_discrete_sequence=
                        px.colors.qualitative
                        .Pastel
                )
                fig9.update_layout(height=300)
                st.plotly_chart(
                    fig9,
                    use_container_width=True)

            with col4:
                device_all = all_df[
                    'device'].value_counts()
                fig10 = px.bar(
                    x=device_all.index,
                    y=device_all.values,
                    title='Device Breakdown',
                    color=device_all.values,
                    color_continuous_scale=
                        'Oranges'
                )
                fig10.update_layout(
                    height=300,
                    template='plotly_white'
                )
                st.plotly_chart(
                    fig10,
                    use_container_width=True)

st.markdown("---")
st.markdown(
    "Built by **Jyotiraditya** | "
    "URL Shortener with Analytics | "
    "Track every click in detail"
)