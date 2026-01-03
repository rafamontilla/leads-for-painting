# -*- coding: utf-8 -*-
"""
Interface Streamlit para o Mega Lead Scraper
Sistema completo para capturar milhares de leads
"""

import streamlit as st
import pandas as pd
import time
from datetime import datetime
from mega_scraper import MegaLeadScraper
# Use local Gemma model - no API limits!
from analyzer_local import analisar_leads_batch
import plotly.express as px
import plotly.graph_objects as go

def main():
    st.set_page_config(
        page_title="Mega Lead Hunter - Aço Forte",
        layout="wide",
        page_icon="🚀",
        initial_sidebar_state="expanded"
    )
    
    # Initialize session state to persist data
    if 'df_leads' not in st.session_state:
        st.session_state.df_leads = None
    if 'search_completed' not in st.session_state:
        st.session_state.search_completed = False
    if 'search_params' not in st.session_state:
        st.session_state.search_params = {}
    
    # Custom CSS
    st.markdown("""
    <style>
    .main > div {padding-top: 2rem;}
    .stButton>button {width: 100%; background-color: #FF6B35; color: white;}
    .stButton>button:hover {background-color: #FF5722;}
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        margin: 0.5rem 0;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Header
    st.title("🚀 Mega Lead Hunter - Sistema Avançado de Geração de Leads")
    st.markdown("""
    ### Captura Milhares de Leads Qualificados para Empresas de Resíduos de Tinta em Pó
    
    **Vantagens do Sistema:**
    - ✅ **Busca em múltiplas cidades** simultaneamente
    - ✅ **Centenas de palavras-chave** otimizadas para sua indústria
    - ✅ **Identificação automática** de potenciais clientes
    - ✅ **Análise com IA** para qualificação de leads
    """)
    
    # Sidebar Configuration
    st.sidebar.header("⚙️ Configurações Avançadas")
    
    # API Key
    google_api_key = st.sidebar.text_input(
        "🔑 Chave API Google AI Studio",
        type="password",
        help="Necessária apenas para análise com IA (opcional)"
    )
    
    # Business Profile
    st.sidebar.header("👤 Perfil do Negócio")
    business_name = st.sidebar.text_input(
        "Nome da Empresa",
        value="Aço Forte",
        help="Nome da sua empresa"
    )
    
    business_description = st.sidebar.text_area(
        "Descrição",
        value="Empresa especializada em coleta e distribuição de resíduos de tinta em pó eletrostática para reaproveitamento industrial",
        height=80
    )
    
    # Search Configuration
    st.sidebar.header("🔍 Configuração da Busca")
    
    search_mode = st.sidebar.radio(
        "Modo de Busca",
        ["🎯 Focado (Rápido)", "🌍 Expandido (Completo)", "⚡ Ultra (Máximo)"],
        index=1
    )
    
    if search_mode == "🎯 Focado (Rápido)":
        target_leads = st.sidebar.slider("Meta de Leads", 100, 500, 200)
        use_all_cities = False
        use_all_keywords = False
        max_workers = 2
    elif search_mode == "🌍 Expandido (Completo)":
        target_leads = st.sidebar.slider("Meta de Leads", 500, 3000, 1500)
        use_all_cities = True
        use_all_keywords = True
        max_workers = 3
    else:  # Ultra
        target_leads = st.sidebar.slider("Meta de Leads", 2000, 10000, 5000)
        use_all_cities = True
        use_all_keywords = True
        max_workers = 4
    
    # Advanced Options
    with st.sidebar.expander("🛠️ Opções Avançadas"):
        custom_keywords = st.text_area(
            "Palavras-chave adicionais (uma por linha)",
            placeholder="pintura industrial\nmetalúrgica\nextrusão",
            height=100
        )
        
        custom_cities = st.text_area(
            "Cidades adicionais (uma por linha)",
            placeholder="São Paulo\nCampinas\nSorocaba",
            height=100
        )
        
        enable_ai_analysis = st.checkbox(
            "Ativar análise com IA",
            value=False,
            help="Analisa e qualifica TODOS os leads usando IA (requer API key)"
        )
        
        if enable_ai_analysis:
            ai_analysis_mode = st.radio(
                "Modo de análise IA:",
                ["Amostra (100 leads)", "Completa (TODOS os leads)"],
                index=1,
                help="Amostra: Rápido, analisa só 100 leads | Completa: Analisa TODOS mas demora mais"
            )
    
    # Main Content Area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.header("📊 Painel de Controle")
        
        # Metrics Preview
        st.subheader("Estimativas da Busca")
        m1, m2, m3, m4 = st.columns(4)
        
        with m1:
            cities_count = 25 if use_all_cities else 1
            st.metric("🏙️ Cidades", cities_count)
        
        with m2:
            keywords_count = 150 if use_all_keywords else 10
            st.metric("🔑 Keywords", keywords_count)
        
        with m3:
            estimated_time = (target_leads // 50) * 2  # 2 min per 50 leads
            st.metric("⏱️ Tempo Estimado", f"{estimated_time} min")
        
        with m4:
            st.metric("🎯 Meta de Leads", f"{target_leads:,}")
    
    with col2:
        st.header("💡 Dicas para Melhores Resultados")
        st.info("""
        **Para maximizar seus resultados:**
        1. Use o modo **Expandido** para cobertura completa
        2. Execute em horários de menor tráfego (manhã cedo)
        3. Analise os leads com IA para melhor qualificação
        4. Exporte e trabalhe os leads quentes primeiro
        """)
    
    # Start Button
    if st.button("🚀 INICIAR CAPTURA DE LEADS", type="primary"):
        if not business_name:
            st.error("Por favor, preencha o nome da empresa")
            return
        
        # Initialize scraper
        scraper = MegaLeadScraper()
        
        # Add custom keywords if provided
        if custom_keywords:
            custom_kw_list = [kw.strip() for kw in custom_keywords.split('\n') if kw.strip()]
            scraper.KEYWORDS_TINTA_PO['custom'] = custom_kw_list
        
        # Add custom cities if provided
        if custom_cities:
            custom_cities_list = [city.strip() for city in custom_cities.split('\n') if city.strip()]
            scraper.INDUSTRIAL_CITIES['custom'] = custom_cities_list
        
        # Progress container
        progress_container = st.container()
        with progress_container:
            st.markdown("### 🔄 Progresso da Captura")
            
            progress_bar = st.progress(0)
            status_text = st.empty()
            metrics_placeholder = st.empty()
            
            # Start time tracking
            start_time = time.time()
            
            # Mock progress updates for demo (replace with actual scraper integration)
            status_text.text("🔍 Inicializando busca em múltiplas fontes...")
            progress_bar.progress(10)
            
            # Run the actual scraper
            with st.spinner("Capturando leads... Isso pode levar alguns minutos..."):
                df_leads = scraper.scrape_mega_leads(
                    setor_base="pintura eletrostática",
                    cidade_base="São Paulo",
                    target_leads=target_leads,
                    use_all_cities=use_all_cities,
                    use_all_keywords=use_all_keywords
                )
            
            progress_bar.progress(80)
            
            # AI Analysis (sample or complete based on user choice)
            if enable_ai_analysis and google_api_key and not df_leads.empty:
                # Determine how many leads to analyze
                analyze_sample = ai_analysis_mode == "Amostra (100 leads)"
                total_leads = len(df_leads)
                leads_to_analyze = min(100, total_leads) if analyze_sample else total_leads
                
                status_text.text(f"🧠 Analisando {leads_to_analyze} leads com IA...")
                
                # Show warning about time
                estimated_time_minutes = (leads_to_analyze * 4) / 60  # 4 seconds per lead
                st.warning(f"""
                ⏱️ **Análise de {leads_to_analyze} leads** {"(Amostra)" if analyze_sample else "(COMPLETA)"}
                - Tempo estimado: ~{estimated_time_minutes:.1f} minutos
                - Rate limit: 15 requisições/minuto (Gemini)
                - {"Analisando apenas uma amostra para economizar tempo" if analyze_sample else "Analisando TODOS os leads - pode demorar!"}
                """)
                
                leads_list = df_leads.to_dict('records')
                business_info = {
                    'name': business_name,
                    'description': business_description,
                    'problems_solved': 'Destinação correta de resíduos de tinta em pó, certificação ambiental',
                    'ideal_customer': 'Empresas com pintura eletrostática que geram resíduos',
                    'differentials': 'Coleta gratuita, certificação ambiental, 25 anos de experiência'
                }
                
                # Process in batches with progress bar
                batch_size = 50  # Process 50 at a time
                all_analysis_results = []
                analysis_progress = st.progress(0)
                analysis_status = st.empty()
                
                # Only analyze the selected number of leads
                leads_to_process = leads_list[:leads_to_analyze]
                
                for i in range(0, leads_to_analyze, batch_size):
                    batch_end = min(i + batch_size, leads_to_analyze)
                    batch = leads_to_process[i:batch_end]
                    
                    analysis_status.text(f"🔄 Analisando leads {i+1} a {batch_end} de {leads_to_analyze}...")
                    
                    # Analyze batch
                    batch_results = analisar_leads_batch(
                        batch,
                        google_api_key,
                        batch_size=1,  # Process one at a time to respect rate limits
                        max_workers=1,  # Single thread to avoid rate limit issues
                        business_info=business_info
                    )
                    
                    all_analysis_results.extend(batch_results)
                    
                    # Update progress
                    progress_percent = (batch_end / leads_to_analyze)
                    analysis_progress.progress(progress_percent)
                    
                    # Show interim results
                    if batch_results:
                        hot_count = sum(1 for r in batch_results if r.get('lead_status') == 'Quente')
                        st.success(f"✅ Lote {i//batch_size + 1}: {hot_count} leads quentes encontrados")
                
                # Merge analysis results with original data
                if all_analysis_results:
                    analysis_df = pd.DataFrame(all_analysis_results)
                    
                    # Add analysis columns to the dataframe
                    if analyze_sample:
                        # For sample mode, only add to the first N rows
                        for col in analysis_df.columns:
                            df_leads.loc[:len(analysis_df)-1, col] = analysis_df[col].values
                        st.info(f"✅ Análise de amostra concluída: {len(analysis_df)} leads analisados de {total_leads} totais")
                    else:
                        # For complete mode, ensure all leads were analyzed
                        if len(analysis_df) == len(df_leads):
                            for col in analysis_df.columns:
                                df_leads[col] = analysis_df[col].values
                            st.success(f"✅ Análise COMPLETA: Todos os {len(df_leads)} leads foram analisados!")
                        else:
                            st.warning(f"⚠️ Análise parcial: {len(analysis_df)} de {len(df_leads)} leads analisados")
                            for col in analysis_df.columns:
                                df_leads.loc[:len(analysis_df)-1, col] = analysis_df[col].values
                    
                    # Final statistics
                    st.success(f"""
                    ✅ **Análise IA concluída para {len(analysis_df)} leads!**
                    - Leads Quentes: {(df_leads['lead_status'] == 'Quente').sum() if 'lead_status' in df_leads else 0}
                    - Leads Mornos: {(df_leads['lead_status'] == 'Morno').sum() if 'lead_status' in df_leads else 0}
                    - Leads Frios: {(df_leads['lead_status'] == 'Frio').sum() if 'lead_status' in df_leads else 0}
                    """)
            
            progress_bar.progress(100)
            status_text.text("✅ Captura concluída com sucesso!")
            
            # Calculate final metrics
            elapsed_time = time.time() - start_time
            
            metrics_placeholder.success(f"""
            ### ✨ Resultados da Captura
            - **Total de Leads Capturados:** {len(df_leads):,}
            - **Tempo Total:** {elapsed_time/60:.1f} minutos
            - **Velocidade:** {len(df_leads)/(elapsed_time/60):.0f} leads/minuto
            - **Cidades Cobertas:** {df_leads['cidade'].nunique() if 'cidade' in df_leads else 'N/A'}
            """)
            
            # SAVE TO SESSION STATE TO PERSIST DATA
            st.session_state.df_leads = df_leads
            st.session_state.search_completed = True
            st.session_state.search_params = {
                'business_name': business_name,
                'target_leads': target_leads,
                'elapsed_time': elapsed_time
            }
        
        # Results Section - Check both current and session state
        if not df_leads.empty:
            # Store in session state if new results
            if not st.session_state.search_completed:
                st.session_state.df_leads = df_leads
                st.session_state.search_completed = True
            
            st.markdown("---")
            st.header("📈 Análise dos Resultados")
            
            # Tabs for different views
            tab1, tab2, tab3, tab4 = st.tabs(["📊 Visão Geral", "🗺️ Mapa", "📋 Dados", "💾 Exportar"])
            
            with tab1:
                # Overview metrics
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("Total de Leads", f"{len(df_leads):,}")
                
                with col2:
                    with_website = df_leads['website_link'].notna().sum() if 'website_link' in df_leads else 0
                    st.metric("Com Website", f"{with_website:,}")
                
                with col3:
                    with_phone = df_leads['telefone'].notna().sum() if 'telefone' in df_leads else 0
                    st.metric("Com Telefone", f"{with_phone:,}")
                
                with col4:
                    if 'potencial_cliente' in df_leads:
                        high_potential = (df_leads['potencial_cliente'] == 'ALTO').sum()
                        st.metric("Alto Potencial", f"{high_potential:,}")
                    else:
                        st.metric("Status", "✅")
                
                # Charts
                if 'cidade' in df_leads:
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        # City distribution
                        city_counts = df_leads['cidade'].value_counts().head(10)
                        fig_city = px.bar(
                            x=city_counts.values,
                            y=city_counts.index,
                            orientation='h',
                            title="Top 10 Cidades com Mais Leads",
                            labels={'x': 'Número de Leads', 'y': 'Cidade'}
                        )
                        st.plotly_chart(fig_city, use_container_width=True)
                    
                    with col2:
                        # Source distribution
                        if 'fonte' in df_leads:
                            source_counts = df_leads['fonte'].value_counts().head(10)
                            fig_source = px.pie(
                                values=source_counts.values,
                                names=[s[:20] + '...' if len(s) > 20 else s for s in source_counts.index],
                                title="Distribuição por Fonte/Keyword"
                            )
                            st.plotly_chart(fig_source, use_container_width=True)
            
            with tab2:
                st.info("🗺️ Visualização geográfica dos leads (em desenvolvimento)")
            
            with tab3:
                # Data filters
                st.subheader("🔍 Filtros")
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    if 'cidade' in df_leads:
                        selected_cities = st.multiselect(
                            "Cidades",
                            df_leads['cidade'].unique(),
                            default=df_leads['cidade'].value_counts().head(3).index.tolist()
                        )
                    else:
                        selected_cities = []
                
                with col2:
                    has_website = st.checkbox("Apenas com website", value=False)
                
                with col3:
                    has_phone = st.checkbox("Apenas com telefone", value=False)
                
                # Apply filters
                filtered_df = df_leads.copy()
                
                if selected_cities and 'cidade' in df_leads:
                    filtered_df = filtered_df[filtered_df['cidade'].isin(selected_cities)]
                
                if has_website and 'website_link' in df_leads:
                    filtered_df = filtered_df[filtered_df['website_link'].notna()]
                
                if has_phone and 'telefone' in df_leads:
                    filtered_df = filtered_df[filtered_df['telefone'].notna()]
                
                # Show data
                st.dataframe(
                    filtered_df,
                    width='stretch',
                    height=600
                )
                
                st.info(f"Mostrando {len(filtered_df)} de {len(df_leads)} leads")
            
            with tab4:
                st.subheader("💾 Opções de Exportação")
                
                # Generate filename
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"mega_leads_{business_name.replace(' ', '_')}_{timestamp}"
                
                col1, col2 = st.columns(2)
                
                with col1:
                    # Full export
                    csv_full = df_leads.to_csv(index=False).encode('utf-8')
                    st.download_button(
                        label=f"📥 Download Completo ({len(df_leads)} leads)",
                        data=csv_full,
                        file_name=f"{filename}_completo.csv",
                        mime="text/csv",
                        key="download_full"
                    )
                
                with col2:
                    # High potential only
                    if 'potencial_cliente' in df_leads:
                        high_df = df_leads[df_leads['potencial_cliente'] == 'ALTO']
                        if not high_df.empty:
                            csv_high = high_df.to_csv(index=False).encode('utf-8')
                            st.download_button(
                                label=f"🔥 Alto Potencial ({len(high_df)} leads)",
                                data=csv_high,
                                file_name=f"{filename}_alto_potencial.csv",
                                mime="text/csv",
                                key="download_high"
                            )
                
                # Excel export
                st.markdown("### 📊 Exportar para Excel")
                if st.button(f"Gerar arquivo Excel com {len(df_leads)} leads"):
                    with pd.ExcelWriter(f"{filename}.xlsx") as writer:
                        df_leads.to_excel(writer, sheet_name='Todos os Leads', index=False)
                        if 'potencial_cliente' in df_leads:
                            high_df = df_leads[df_leads['potencial_cliente'] == 'ALTO']
                            if not high_df.empty:
                                high_df.to_excel(writer, sheet_name='Alto Potencial', index=False)
                    st.success(f"✅ Arquivo Excel '{filename}.xlsx' gerado com sucesso!")
                
                # Statistics summary
                st.markdown("### 📊 Resumo para Relatório")
                summary = f"""
                **RELATÓRIO DE CAPTAÇÃO DE LEADS**
                
                Data: {datetime.now().strftime('%d/%m/%Y %H:%M')}
                Empresa: {business_name}
                
                **Resultados:**
                - Total de leads capturados: {len(df_leads):,}
                - Leads com website: {df_leads['website_link'].notna().sum() if 'website_link' in df_leads else 0:,}
                - Leads com telefone: {df_leads['telefone'].notna().sum() if 'telefone' in df_leads else 0:,}
                - Cidades cobertas: {df_leads['cidade'].nunique() if 'cidade' in df_leads else 'N/A'}
                
                **Configuração utilizada:**
                - Modo de busca: {search_mode}
                - Meta de leads: {target_leads:,}
                - Tempo de execução: {elapsed_time/60:.1f} minutos
                """
                
                st.text_area("Resumo", summary, height=300)
    
    # Display saved results if they exist and no current search is running
    if st.session_state.search_completed and st.session_state.df_leads is not None:
        st.markdown("---")
        st.header("📂 Resultados Salvos da Última Busca")
        
        saved_df = st.session_state.df_leads
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total de Leads Salvos", f"{len(saved_df):,}")
        with col2:
            if st.button("🗑️ Limpar Resultados Salvos"):
                st.session_state.df_leads = None
                st.session_state.search_completed = False
                st.rerun()
        with col3:
            # Quick export of saved results
            csv = saved_df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label=f"📥 Baixar Resultados Salvos ({len(saved_df)} leads)",
                data=csv,
                file_name=f"leads_salvos_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv",
                key="download_saved"
            )
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666;'>
        <p>🚀 Mega Lead Hunter v2.0 | Desenvolvido para Aço Forte</p>
        <p>Sistema avançado de captação massiva de leads B2B</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()