# -*- coding: utf-8 -*-
"""
Mega Lead Scraper - Sistema avançado para capturar milhares de leads
Desenvolvido para Aço Forte - Especialista em resíduos de tinta em pó eletrostática
"""

import time
import asyncio
from playwright.sync_api import sync_playwright, TimeoutError
import pandas as pd
import re
import json
import numpy as np
from geopy.geocoders import Nominatim
from geopy.extra.rate_limiter import RateLimiter
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
from typing import List, Dict, Set, Tuple
import itertools
import random

# --- CONFIGURAÇÕES EXPANDIDAS ---
HEADLESS_MODE = True
MAX_CONCURRENT_BROWSERS = 3
DYNAMIC_WAIT_TIMEOUT = 5000

class MegaLeadScraper:
    """Sistema avançado de geração de leads com múltiplas estratégias"""
    
    def __init__(self):
        self.leads_unicos = set()
        self.leads_lock = threading.Lock()
        self.total_leads_collected = 0
        
        # Keywords expandidas para indústrias que geram resíduo de tinta em pó
        self.KEYWORDS_TINTA_PO = {
            'core': [
                'pintura eletrostática',
                'pintura industrial',
                'pintura a pó',
                'cabine de pintura',
                'aplicação de tinta em pó'
            ],
            'industries': [
                'metalúrgica',
                'serralheria',
                'estruturas metálicas',
                'esquadrias de alumínio',
                'móveis de metal',
                'indústria de móveis metálicos',
                'fabricação de peças metálicas',
                'usinagem de metais',
                'fundição',
                'galvanoplastia',
                'caldeiraria',
                'fabricação de portões',
                'gradil metálico',
                'corrimão de alumínio'
            ],
            'aluminum': [
                'extrusão de alumínio',
                'perfis de alumínio',
                'anodização de alumínio',
                'beneficiamento de alumínio',
                'fábrica de alumínio',
                'indústria de alumínio'
            ],
            'automotive': [
                'autopeças',
                'peças automotivas',
                'componentes automotivos',
                'indústria automotiva',
                'fabricação de autopeças',
                'usinagem automotiva',
                'estamparia automotiva'
            ],
            'appliances': [
                'eletrodomésticos',
                'linha branca',
                'fabricação de eletrodomésticos',
                'componentes para eletrodomésticos',
                'indústria de refrigeração',
                'ar condicionado industrial'
            ],
            'construction': [
                'construção metálica',
                'estrutura metálica para construção',
                'galpões metálicos',
                'cobertura metálica',
                'telhas metálicas',
                'steel frame',
                'drywall com estrutura metálica'
            ],
            'furniture': [
                'móveis hospitalares',
                'móveis escolares',
                'móveis para escritório metálicos',
                'estantes metálicas',
                'arquivo de aço',
                'cofres e armários metálicos'
            ],
            'machinery': [
                'máquinas industriais',
                'equipamentos industriais',
                'fabricação de máquinas',
                'manutenção industrial',
                'recuperação de equipamentos',
                'implementos agrícolas',
                'máquinas agrícolas'
            ]
        }
        
        # Cidades industriais de São Paulo (expandido)
        self.INDUSTRIAL_CITIES = {
            'grande_sao_paulo': [
                'São Paulo', 'Guarulhos', 'São Bernardo do Campo', 
                'Santo André', 'São Caetano do Sul', 'Diadema', 
                'Mauá', 'Osasco', 'Barueri', 'Cotia', 'Taboão da Serra',
                'Embu das Artes', 'Itapecerica da Serra', 'Suzano',
                'Mogi das Cruzes', 'Ferraz de Vasconcelos', 'Poá'
            ],
            'interior_industrial': [
                'Campinas', 'Sorocaba', 'São José dos Campos',
                'Jundiaí', 'Piracicaba', 'Limeira', 'Americana',
                'Santa Bárbara d\'Oeste', 'Indaiatuba', 'Itu',
                'Salto', 'Rio Claro', 'Araras', 'Mogi Guaçu',
                'Taubaté', 'Jacareí', 'Pindamonhangaba'
            ],
            'regions': [
                'ABCD Paulista', 'Região de Campinas', 'Vale do Paraíba',
                'Região de Sorocaba', 'Região de Ribeirão Preto',
                'Região de São José do Rio Preto', 'Região de Bauru'
            ]
        }
        
        # CNAEs relacionados (códigos de atividade econômica)
        self.CNAES_RELACIONADOS = [
            '25.11-0',  # Fabricação de estruturas metálicas
            '25.12-8',  # Fabricação de esquadrias de metal
            '25.21-7',  # Fabricação de tanques e caldeiras
            '25.22-5',  # Fabricação de caldeiras geradoras de vapor
            '25.31-4',  # Fabricação de artigos de serralheria
            '25.32-2',  # Fabricação de artefatos de trefilados
            '25.39-0',  # Serviços de usinagem, solda e tratamento
            '25.91-8',  # Fabricação de embalagens metálicas
            '25.92-6',  # Fabricação de produtos de arame
            '25.93-4',  # Fabricação de artigos de metal
            '25.99-3',  # Fabricação de produtos de metal não especificados
            '24.41-5',  # Metalurgia do alumínio
            '24.42-3',  # Metalurgia de metais não-ferrosos
            '24.51-2',  # Fundição de ferro e aço
            '24.52-1',  # Fundição de metais não-ferrosos
            '29.10-7',  # Fabricação de automóveis
            '29.30-1',  # Fabricação de cabines e carrocerias
            '29.45-0',  # Fabricação de peças automotivas
            '31.01-2',  # Fabricação de móveis com predominância de madeira
            '31.02-1',  # Fabricação de móveis com predominância de metal
            '27.51-1',  # Fabricação de fogões e refrigeradores
            '27.59-7',  # Fabricação de eletrodomésticos
            '28.11-9',  # Fabricação de motores e turbinas
            '28.12-7',  # Fabricação de equipamentos hidráulicos
            '28.13-5',  # Fabricação de válvulas e compressores
        ]

    def get_city_coordinates(self, cidade: str) -> Tuple[float, float]:
        """Obtém coordenadas da cidade"""
        try:
            geolocator = Nominatim(user_agent="mega_lead_scraper")
            geocode = RateLimiter(geolocator.geocode, min_delay_seconds=1)
            location = geocode(f"{cidade}, São Paulo, Brasil", exactly_one=True, timeout=10)
            
            if location:
                return (location.latitude, location.longitude)
            return None
        except Exception as e:
            print(f"❌ Erro na geocodificação de {cidade}: {e}")
            return None

    def generate_expanded_grid(self, lat: float, lon: float, radius_km: int = 20, density: int = 15) -> List[Tuple[float, float]]:
        """Gera grade expandida de coordenadas com maior densidade"""
        grid = []
        lat_change = 1.0 / 111.0
        lon_change = 1.0 / (111.0 * abs(np.cos(np.deg2rad(lat))))
        
        # Grade hexagonal para melhor cobertura
        for ring in range(density):
            if ring == 0:
                grid.append((lat, lon))
            else:
                points_in_ring = 6 * ring
                for i in range(points_in_ring):
                    angle = 2 * np.pi * i / points_in_ring
                    dist = (ring / density) * radius_km
                    new_lat = lat + (dist * lat_change * np.cos(angle))
                    new_lon = lon + (dist * lon_change * np.sin(angle))
                    grid.append((new_lat, new_lon))
        
        return grid

    def generate_search_combinations(self) -> List[str]:
        """Gera todas as combinações de palavras-chave para busca"""
        combinations = []
        
        # Combinações diretas
        for category, keywords in self.KEYWORDS_TINTA_PO.items():
            combinations.extend(keywords)
        
        # Combinações cruzadas para maior cobertura
        core_keywords = self.KEYWORDS_TINTA_PO['core']
        for industry in self.KEYWORDS_TINTA_PO['industries']:
            for core in core_keywords[:2]:  # Limita para não explodir
                combinations.append(f"{industry} {core}")
        
        # Adiciona variações
        variations = []
        for combo in combinations:
            variations.append(combo)
            variations.append(f"empresa de {combo}")
            variations.append(f"indústria de {combo}")
            variations.append(f"fábrica de {combo}")
        
        return list(set(variations))  # Remove duplicatas

    def scrape_single_search(self, query: str, location: str = None, coords: Tuple[float, float] = None, max_results: int = 60) -> List[Dict]:
        """Executa uma única busca com extração otimizada"""
        leads = []
        
        if coords:
            maps_url = f"https://www.google.com/maps/search/{query.replace(' ', '+')}/@{coords[0]},{coords[1]},14z"
        elif location:
            maps_url = f"https://www.google.com/maps/search/{query.replace(' ', '+')}+{location.replace(' ', '+')}"
        else:
            maps_url = f"https://www.google.com/maps/search/{query.replace(' ', '+')}"
        
        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=HEADLESS_MODE,
                args=["--no-sandbox", "--disable-dev-shm-usage", "--disable-blink-features=AutomationControlled"]
            )
            page = browser.new_page()
            page.set_viewport_size({"width": 1920, "height": 1080})
            
            try:
                page.goto(maps_url, timeout=30000, wait_until="domcontentloaded")
                
                # Handle consent
                try:
                    page.locator('button:has-text("Reject all"), button:has-text("Rejeitar tudo")').first.click(timeout=3000)
                    page.wait_for_timeout(1000)
                except:
                    pass
                
                # Wait for results
                results_selector = 'div[role="feed"]'
                business_selector = f'{results_selector} a[href*="google.com/maps/place/"]'
                
                try:
                    page.wait_for_selector(business_selector, timeout=10000)
                except:
                    print(f"  ⚠️ Sem resultados para: {query[:50]}")
                    browser.close()
                    return leads
                
                # Scroll aggressivo para carregar mais resultados
                last_height = 0
                stable_count = 0
                max_scrolls = 20  # Mais tentativas de scroll
                
                for i in range(max_scrolls):
                    # Scroll múltiplo
                    for _ in range(3):
                        page.locator(results_selector).evaluate("el => el.scrollTop = el.scrollHeight")
                        page.wait_for_timeout(500)
                    
                    # Check altura
                    current_height = page.locator(results_selector).evaluate("el => el.scrollHeight")
                    
                    if current_height == last_height:
                        stable_count += 1
                        if stable_count >= 3:
                            break
                    else:
                        stable_count = 0
                    
                    last_height = current_height
                    
                    # Check se atingiu o limite
                    current_results = len(page.query_selector_all(business_selector))
                    if current_results >= max_results:
                        break
                
                # Coleta todos os links
                business_links = page.query_selector_all(business_selector)[:max_results]
                
                for i, link in enumerate(business_links):
                    try:
                        href = link.get_attribute('href')
                        if not href:
                            continue
                        
                        # Extrai place_id do URL
                        place_id_match = re.search(r'/place/([^/]+)/', href)
                        if place_id_match:
                            place_id = place_id_match.group(1)
                            
                            with self.leads_lock:
                                if place_id in self.leads_unicos:
                                    continue
                                self.leads_unicos.add(place_id)
                        
                        # Click no link
                        link.click(timeout=5000)
                        page.wait_for_timeout(1500)
                        
                        # Extrai dados - FIXED selectors for actual business name
                        nome = None
                        # Try multiple selectors in order of specificity
                        name_selectors = [
                            'h1.DUwDvf.lfPIob',  # Main business name selector
                            'h1.DUwDvf',  # Fallback to parent
                            '[data-attrid="title"] span',  # Alternative selector
                            'div.qBF1Pd.fontHeadlineSmall',  # Another alternative
                            'h1[jstcache]',  # Generic h1 with cache
                        ]
                        
                        for selector in name_selectors:
                            try:
                                elements = page.locator(selector).all()
                                for element in elements:
                                    text = element.inner_text(timeout=500)
                                    # Skip common non-business names
                                    if text and text not in ['Resultados', 'Results', 'Directions', 'Rotas', 'Save', 'Salvar', 'Share', 'Compartilhar']:
                                        nome = text
                                        break
                                if nome:
                                    break
                            except:
                                pass
                        
                        # If still no name, try to extract from the page title
                        if not nome or nome == 'Resultados':
                            try:
                                page_title = page.title()
                                # Extract business name from title (usually "Business Name - Google Maps")
                                if ' - ' in page_title and 'Google' in page_title:
                                    nome = page_title.split(' - ')[0].strip()
                            except:
                                pass
                        
                        # Final fallback
                        if not nome or nome == 'Resultados':
                            # Try to get from the URL place_id which often contains the business name
                            if place_id:
                                # URL decode the place_id to get readable text
                                import urllib.parse
                                decoded_name = urllib.parse.unquote(place_id)
                                # Clean up common URL artifacts
                                decoded_name = decoded_name.replace('+', ' ').replace('%20', ' ')
                                # Take the first part before any special characters
                                decoded_name = decoded_name.split('@')[0].split('/')[0]
                                if len(decoded_name) > 3 and not decoded_name.startswith('ChIJ'):  # Not a Google ID
                                    nome = decoded_name
                                else:
                                    nome = f"Empresa_{place_id[:10]}"
                            else:
                                nome = "Empresa Sem Nome"
                        
                        # Coleta outros dados
                        website = None
                        for selector in ['a[data-item-id="authority"]', 'a[aria-label*="Website"]']:
                            try:
                                website = page.locator(selector).first.get_attribute('href', timeout=1000)
                                if website:
                                    break
                            except:
                                pass
                        
                        telefone = None
                        for selector in ['button[data-tooltip*="phone"]', '[data-local-attribute="d3ph"]']:
                            try:
                                telefone = page.locator(selector).first.inner_text(timeout=1000)
                                if telefone:
                                    break
                            except:
                                pass
                        
                        endereco = None
                        for selector in ['button[data-item-id="address"]', '[data-item-id="address"]']:
                            try:
                                endereco = page.locator(selector).first.inner_text(timeout=1000)
                                if endereco:
                                    break
                            except:
                                pass
                        
                        lead = {
                            'nome': nome,
                            'endereco': endereco,
                            'telefone': telefone,
                            'website_link': website,
                            'place_id': place_id if 'place_id' in locals() else str(hash(nome))[:10],
                            'url': page.url,
                            'fonte': query,
                            'cidade': location or 'N/A'
                        }
                        
                        leads.append(lead)
                        self.total_leads_collected += 1
                        
                        if self.total_leads_collected % 10 == 0:
                            print(f"    ✓ {self.total_leads_collected} leads coletados até agora...")
                        
                    except Exception as e:
                        if 'timeout' not in str(e).lower():
                            print(f"    ❌ Erro no lead {i+1}: {str(e)[:50]}")
                        continue
                
            except Exception as e:
                print(f"  ❌ Erro na busca '{query[:30]}': {str(e)[:100]}")
            finally:
                browser.close()
        
        return leads

    def parallel_scrape(self, searches: List[Dict], max_workers: int = 3) -> List[Dict]:
        """Executa múltiplas buscas em paralelo"""
        all_leads = []
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = []
            
            for search in searches:
                future = executor.submit(
                    self.scrape_single_search,
                    search['query'],
                    search.get('location'),
                    search.get('coords'),
                    search.get('max_results', 50)
                )
                futures.append(future)
                time.sleep(0.5)  # Pequeno delay entre submissões
            
            for future in as_completed(futures):
                try:
                    leads = future.result(timeout=60)
                    all_leads.extend(leads)
                except Exception as e:
                    print(f"  ❌ Erro em busca paralela: {e}")
        
        return all_leads

    def scrape_mega_leads(self, 
                         setor_base: str = "extrusão de alumínio",
                         cidade_base: str = "São Paulo",
                         target_leads: int = 5000,
                         use_all_cities: bool = True,
                         use_all_keywords: bool = True) -> pd.DataFrame:
        """
        Método principal para coletar milhares de leads
        """
        print(f"\n{'='*60}")
        print(f"🚀 MEGA SCRAPER - Objetivo: {target_leads} leads")
        print(f"{'='*60}\n")
        
        all_leads = []
        searches_to_perform = []
        
        # 1. Prepara lista de cidades
        cities = []
        if use_all_cities:
            cities.extend(self.INDUSTRIAL_CITIES['grande_sao_paulo'])
            cities.extend(self.INDUSTRIAL_CITIES['interior_industrial'])
        else:
            cities = [cidade_base]
        
        print(f"📍 Cidades alvo: {len(cities)} cidades")
        
        # 2. Prepara palavras-chave
        if use_all_keywords:
            keywords = self.generate_search_combinations()
        else:
            keywords = [setor_base]
            # Adiciona variações do setor base
            keywords.extend([
                f"{setor_base} industrial",
                f"empresa de {setor_base}",
                f"fábrica de {setor_base}",
                f"{setor_base} São Paulo"
            ])
        
        print(f"🔑 Palavras-chave: {len(keywords)} combinações")
        
        # 3. Cria matriz de buscas (limitada para não explodir)
        max_searches = 200  # Limite de buscas únicas
        search_combinations = list(itertools.product(keywords[:20], cities[:10]))
        random.shuffle(search_combinations)  # Randomiza para variedade
        
        for keyword, city in search_combinations[:max_searches]:
            # Busca por nome da cidade
            searches_to_perform.append({
                'query': keyword,
                'location': city,
                'max_results': 60
            })
            
            # Busca por coordenadas (se disponível)
            coords = self.get_city_coordinates(city)
            if coords:
                searches_to_perform.append({
                    'query': keyword,
                    'coords': coords,
                    'max_results': 60
                })
        
        print(f"🔍 Total de buscas planejadas: {len(searches_to_perform)}")
        print(f"\n{'='*60}")
        print("Iniciando coleta massiva de dados...")
        print(f"{'='*60}\n")
        
        # 4. Executa buscas em lotes
        batch_size = 10
        for i in range(0, len(searches_to_perform), batch_size):
            if self.total_leads_collected >= target_leads:
                print(f"\n✅ Meta atingida! {self.total_leads_collected} leads coletados!")
                break
            
            batch = searches_to_perform[i:i+batch_size]
            print(f"\n📦 Processando lote {i//batch_size + 1}/{len(searches_to_perform)//batch_size + 1}")
            
            batch_leads = self.parallel_scrape(batch, max_workers=3)
            all_leads.extend(batch_leads)
            
            print(f"  ✓ Lote concluído: {len(batch_leads)} novos leads")
            print(f"  📊 Total acumulado: {self.total_leads_collected} leads únicos")
            
            # Pausa entre lotes
            if i + batch_size < len(searches_to_perform):
                time.sleep(2)
        
        # 5. Cria DataFrame e remove duplicatas finais
        df = pd.DataFrame(all_leads)
        
        if not df.empty:
            # Remove duplicatas por place_id
            df = df.drop_duplicates(subset=['place_id'], keep='first')
            
            # Adiciona metadados
            df['data_coleta'] = pd.Timestamp.now()
            df['potencial_cliente'] = df['fonte'].apply(lambda x: 
                'ALTO' if any(kw in x.lower() for kw in ['pintura', 'eletrostática', 'metalúrgica', 'alumínio']) 
                else 'MÉDIO'
            )
            
            # Ordena por relevância
            df = df.sort_values(by=['potencial_cliente', 'cidade'], ascending=[False, True])
        
        print(f"\n{'='*60}")
        print(f"🎉 COLETA FINALIZADA!")
        print(f"  • Leads únicos coletados: {len(df)}")
        print(f"  • Cidades cobertas: {df['cidade'].nunique() if not df.empty else 0}")
        print(f"  • Keywords utilizadas: {df['fonte'].nunique() if not df.empty else 0}")
        print(f"{'='*60}\n")
        
        return df

def main():
    """Função principal para testar o Mega Scraper"""
    
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║          MEGA LEAD SCRAPER - AÇO FORTE                  ║
    ║   Sistema Avançado de Captura de Milhares de Leads      ║
    ╚══════════════════════════════════════════════════════════╝
    """)
    
    scraper = MegaLeadScraper()
    
    # Configurações do usuário
    config = {
        'setor_base': 'pintura eletrostática',  # Foco principal
        'cidade_base': 'São Paulo',
        'target_leads': 3000,  # Meta de leads
        'use_all_cities': True,  # Buscar em todas as cidades industriais
        'use_all_keywords': True  # Usar todas as palavras-chave relacionadas
    }
    
    print(f"Configuração:")
    print(f"  • Setor base: {config['setor_base']}")
    print(f"  • Cidade base: {config['cidade_base']}")
    print(f"  • Meta de leads: {config['target_leads']}")
    print(f"  • Busca expandida: {'Sim' if config['use_all_cities'] else 'Não'}")
    print(f"  • Keywords expandidas: {'Sim' if config['use_all_keywords'] else 'Não'}")
    print()
    
    # Executa o scraping
    df_leads = scraper.scrape_mega_leads(**config)
    
    if not df_leads.empty:
        # Salva resultados
        timestamp = pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')
        filename = f"mega_leads_acoforte_{timestamp}.csv"
        df_leads.to_csv(filename, index=False, encoding='utf-8')
        
        print(f"✅ Arquivo salvo: {filename}")
        
        # Estatísticas
        print(f"\n📊 ESTATÍSTICAS DOS LEADS:")
        print(f"  • Total de leads: {len(df_leads)}")
        print(f"  • Com website: {df_leads['website_link'].notna().sum()}")
        print(f"  • Com telefone: {df_leads['telefone'].notna().sum()}")
        print(f"  • Potencial ALTO: {(df_leads['potencial_cliente'] == 'ALTO').sum()}")
        print(f"  • Potencial MÉDIO: {(df_leads['potencial_cliente'] == 'MÉDIO').sum()}")
        
        # Top cidades
        print(f"\n🏙️ TOP 5 CIDADES COM MAIS LEADS:")
        top_cities = df_leads['cidade'].value_counts().head()
        for city, count in top_cities.items():
            print(f"  • {city}: {count} leads")
        
        # Top keywords
        print(f"\n🔑 TOP 5 KEYWORDS MAIS PRODUTIVAS:")
        top_keywords = df_leads['fonte'].value_counts().head()
        for keyword, count in top_keywords.items():
            print(f"  • {keyword[:50]}: {count} leads")
    else:
        print("❌ Nenhum lead foi coletado.")

if __name__ == "__main__":
    main()