# -*- coding: utf-8 -*-
"""
Local Gemma AI Analyzer - runs completely offline without API limits

Betim
Joinville
Curitiba
Sorocaba 
São José dos Campos
Piracicaba
Jundiaí
Resende
São Bento do Sul
Caxias do Sul
Porto Alegre
Canoas São Leopoldo
Novo Hamburgo
Sumaré 
Volta Redonda
Duque de Caxias 
Uberlândia
Tubarão
"""
import json
import time
import re
import torch
import requests
from bs4 import BeautifulSoup
import urllib.parse
from transformers import AutoTokenizer, AutoModelForCausalLM

# Global model cache to avoid reloading
_model = None
_tokenizer = None

def load_gemma_model():
    """Load Gemma model once and cache it"""
    global _model, _tokenizer
    
    if _model is None:
        print("🤖 Loading local Gemma-3-4B-IT model with GPU optimization...")
        
        # Check for GPU
        if torch.cuda.is_available():
            print(f"🎮 GPU detected: {torch.cuda.get_device_name(0)}")
            print(f"📊 GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB")
        else:
            print("⚠️ No GPU detected, using CPU (will be slower)")
        
        from transformers import BitsAndBytesConfig
        
        # 4-bit quantization to fit in 8GB GPU
        quantization_config = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_compute_dtype=torch.float16,
            bnb_4bit_use_double_quant=True,
            bnb_4bit_quant_type="nf4"
        )
        
        # Load Gemma 3 4B with trust_remote_code to handle custom model
        _tokenizer = AutoTokenizer.from_pretrained(
            "google/gemma-3-4b-it",
            trust_remote_code=True
        )
        
        print("📦 Downloading/Loading Gemma 3 4B (this may take a few minutes first time)...")
        
        _model = AutoModelForCausalLM.from_pretrained(
            "google/gemma-3-4b-it",
            quantization_config=quantization_config,
            device_map="auto",
            torch_dtype=torch.bfloat16,
            trust_remote_code=True,  # Required for Gemma 3
            low_cpu_mem_usage=True
        )
        
        print("✅ Model loaded on GPU with 4-bit quantization!")
        print(f"📍 Model device: {next(iter(_model.parameters())).device}")
    
    return _model, _tokenizer

def clean_text_basic(text):
    """Basic text cleaning"""
    if text is None or text == "N/A":
        return ""
    
    text = str(text)
    text = text.replace('\n', ' ').replace('\r', ' ').replace('\t', ' ')
    text = ' '.join(text.split())
    
    return text.strip()

def scrape_website_content(url, max_chars=2000):
    """
    Scrape website content for AI analysis
    Returns cleaned text content from the website
    """
    if not url or url.lower() in ['n/a', 'none', '']:
        return ""
    
    # Ensure URL has protocol
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        # Set timeout to avoid hanging
        response = requests.get(url, headers=headers, timeout=10, verify=False)
        response.raise_for_status()
        
        # Parse HTML
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style", "nav", "header", "footer"]):
            script.decompose()
        
        # Get text content
        text = soup.get_text()
        
        # Clean up text
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = ' '.join(chunk for chunk in chunks if chunk)
        
        # Limit length and focus on key information
        if len(text) > max_chars:
            # Try to keep most relevant parts
            text = text[:max_chars]
            # Cut at word boundary
            last_space = text.rfind(' ')
            if last_space > max_chars * 0.8:
                text = text[:last_space]
        
        return text
    
    except Exception as e:
        # Return empty string on any error (don't let scraping block analysis)
        return ""

def analisar_lead_local(negocio_info: dict, api_key: str = None, business_info: dict = None, verbose: bool = False) -> dict:
    """
    Analyze lead using local Gemma model - no API needed!
    """
    # Load model (cached after first load)
    model, tokenizer = load_gemma_model()
    
    # Clean the data
    nome = clean_text_basic(negocio_info.get('nome', ''))
    endereco = clean_text_basic(negocio_info.get('endereco', ''))
    website = clean_text_basic(negocio_info.get('website_link', ''))
    telefone = clean_text_basic(negocio_info.get('telefone', ''))
    fonte = clean_text_basic(negocio_info.get('fonte', ''))
    
    # Scrape website content for better analysis
    website_content = ""
    if website and website not in ['N/A', 'n/a', '']:
        if verbose:
            print(f"🌐 Scraping website: {website[:50]}...")
        website_content = scrape_website_content(website)
        if website_content and verbose:
            print(f"📄 Website content: {len(website_content)} chars")
    
    # Prepare website info for prompt
    website_info = f"\nConteúdo do site: {website_content[:1500]}" if website_content else ""
    
    # Build specific scoring logic for Aço Forte waste management business
    prompt = f"""Você é especialista em qualificação para a AÇO FORTE (descrição abaixo) - empresa que VENDE tinta em pó eletrostática; seu objetivo é encontrar um tipo de lead específico para vender cinza e classifica-los de acordo com alguns criterios (descritos abaixo):
    
Empresa Aço Forte

setor de negocios para achar leads:
empresas que fazem moveis cinza, extrusao de aluminio, pintura de metais, fabrição de perfil de aluminio, e setores correlatos **QUE NECESSARIAMENTE QUEIRAM COMPRAR TINTA EM PO ELETROSTATICA CINZA**.

descrição da empresa Aço Forte:
Empresa que atua na distribuição de sobras de tintas em pó (base poliester ou base hibrida) derivadas de pintura eletrostatica para reaproveitamento industrial; a Aço Forte compra residuos de tinta em po eletrostatica de diversas empresas para vender esse residuo reciclado para outras empresas que precisem de tinta eletrostatica para pintura de superficies metalicas. 

Que problemas a Aço Forte resolve?
Fornecimento de tinta em pó reciclada ambientalmente correta e por um preço acessível.

Quem é o perfil de cliente ideal da Aço Forte?

Empresas que CERTAMENTE tenham interesse em comprar tinta eletrostatica (de preferencia cinza 7024 e empresa grandes como as que participam de licitação pública, que comprarão grandes quantidades de tinta):
exemplos:
	•  Empresas de moveis escolares
	•  Empresas de armários de aço
	•  Fabricas de banquetas ou cadeiras
	•  Fabricas de gôndolas ou display
	


Diferenciais da Aço Forte
•  Preço competitivo
•  Fornecimento de certificação ambiental se necessario
•  Coleta e distribuição do resíduo com responsabilidade ambiental: Processos alinhados a normas ecológicas.
•  Frete incluso: Facilita a logística sem custos extras para o cliente.
•  Empresa consolidada no mercado com mais de 25 anos: Credibilidade e rede estabelecida para parcerias duradouras.

    

EMPRESAS ANALISADAS:
Nome: {nome if nome and nome != 'Resultados' else 'Nome não identificado'}  
Endereço: {endereco[:80] if endereco else 'Não informado'}
Website: {website if website else 'Não informado'}
Fonte da busca: {fonte if fonte else 'industrial'}{website_info}


AVALIAÇÃO CRITERIOSA:

🔴 NOTA 9-10 (QUENTE) - CLIENTES PERFEITOS:
Empresas que CERTAMENTE tenham interesse em comprar tinta eletrostatica (de preferencia cinza 7024 e empresa que participam de licitação pública):
Exemplos ideais de empresas para se comprar sobras de tinta em po eletrostatica:
    • Empresas de estruturas metálicas de grande escala (COMPRAM MUITA TINTA), com mais de duas cabines de pintura, que suportem grande demanda de trabalho com linha continua de pintura (exemplo real: Dallemole)
    • Fábricas de eletrodomésticos de grande porte (COMPRAM MUITA TINTA), linha branca
    • Fábricas de perfil de aluminio de grande porte (COMPRAM MUITA TINTA)
    • Empresas de pintura eletrostática de grande porte (COMPRAM MUITA TINTA)
    • Empresas que sejam certificadas ISO 9001 ou ISO 14001 
    • Empresas que prestam serviço de pintura com tinta eletrostatica em larga estacala (COMPRAM MUITA TINTA)

🟡 NOTA 6-8 (MORNO) - CLIENTES PROVÁVEIS:
Empresa que PROVAVELMENTE COMPREM tinta eletrostatica:
• Metalúrgicas (TALVEZ compram)
• Indústria móveis metálicos  que TALVEZ COMPREM tinta
• Fábrica estruturas metálicas que usa pintura ocasional; TALVEZ COMPREM
• Manutenção industrial (TALVEZ GERAM)
• Fábrica de maquinário pesado (TALVEZ COMPREM TINTA)

🔵 NOTA 3-5 (FRIO) - CLIENTES IMPROVÁVEIS:
Quaiquer empresas que PROVAVELMENTE NÂO TENHAM INTERESSE EM COMPRAR TINTA ELTROSTATICA:
• Serralherias (pouco volume)
• Empresas com nome genérico/incerto

⚫ NOTA 0-2 (EXCLUIR) - NÃO SÃO CLIENTES:
TODAS EMPRESAS QUE CERTAMENTE NÂO TEM INTERESSE EM COMPRAR TINTA ELTROSTATICA OU CERTAMENTE NÃO GERAM RESIDUO DE TINTA ELETROSTATICA:
• LOJAS/REVENDAS autopeças (só comercializam, não produzem!)
• Mecânicas, borracharias (não usam tinta em pó)
• Comércio geral, alimentação, serviços
• Qualquer empresa SEM processo fabril/pintura
• Construção civil (raramente usa)

PENALIZAÇÕES SEVERAS (-10 pontos):
• Palavras "loja", "autopeças", "distribuidora" = REVENDA
• Claramente só comércio sem produção
• Serviços sem relação com metal/pintura

BÔNUS (+2 pontos):
• "Fábrica", "indústria", "pintura" no nome
• Endereço em zona industrial

BÔNUS (+10 pontos):
•"cinza", "tinta eletrostatica", "indústria", "pintura", "pintura eletrostatica", "pintura eletrostática", "eletrostatica", "eletrostática", "perfil de aluminio", "perfil de alumínio" ou qualquer outro termo que no nome que revele 100% de certeza que a empresa GERA residuo de tinta eletrostatica ou COMPRE tinta eletrostatica
• Endereço em zona industrial

Analise "{nome}" ESPECIFICAMENTE e responda:
{{"pontuacao_dor": <0-10 (deve ser baseada nos problemas que a Aço Forte resolve)>, "justificativa": "<Explique: 1) Se COMPRA tinta eletrostatica, 2) Volume estimado (grande/médio/pequeno), 3) Certeza (alto/médio/baixo), 4) O porquê da empresa analisada querer ou não fazer negócio com a Aço Forte>", "lead_status": "<Quente se maior que 7, Morno se 4-6, Frio se 0-3>"}}"""

    try:
        # Tokenize input
        inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=10240)
        
        # Move inputs to GPU if available
        if torch.cuda.is_available():
            inputs = {k: v.cuda() for k, v in inputs.items()}
        
        # Generate response with settings for varied analysis
        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_new_tokens=500,  # Much more tokens for complete detailed Portuguese responses
                temperature=0.3,    # Higher temperature for more variation
                do_sample=True,     # Enable sampling for variety
                top_p=0.9,         # Nucleus sampling
                pad_token_id=tokenizer.eos_token_id,
                use_cache=True
            )
        
        # Decode response
        response_text = tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        # Extract JSON from response (Gemma includes the prompt in output)
        # Look for JSON pattern more carefully
        if verbose:
            print(f"Raw response length: {len(response_text)}")
        
        # Try multiple extraction methods
        json_text = None
        
        # Method 1: Look for last complete JSON block
        json_start = response_text.rfind('{')
        json_end = response_text.rfind('}') + 1
        
        if json_start >= 0 and json_end > json_start:
            json_text = response_text[json_start:json_end]
        
        # Method 2: Look for JSON after specific markers
        if not json_text:
            markers = ['```json', '```', '{']
            for marker in markers:
                if marker in response_text:
                    start = response_text.rfind(marker)
                    if marker == '{':
                        json_start = start
                        json_end = response_text.rfind('}', start) + 1
                    else:
                        # Look for opening brace after marker
                        start = response_text.find('{', start)
                        if start >= 0:
                            json_start = start
                            json_end = response_text.rfind('}', start) + 1
                    
                    if json_start >= 0 and json_end > json_start:
                        json_text = response_text[json_start:json_end]
                        break
        
        if json_text:
            # Clean up special characters
            json_text = json_text.replace(''', "'").replace(''', "'")
            json_text = json_text.replace('"', '"').replace('"', '"')
            json_text = json_text.replace('–', '-').replace('—', '-')
            
            if verbose:
                print(f"Extracted JSON: {json_text}")
            
            try:
                # Parse JSON
                result = json.loads(json_text)
                
                # Ensure proper status based on score
                score = result.get('pontuacao_dor', 5)
                if score >= 7:
                    result['lead_status'] = 'Quente'
                elif score >= 4:
                    result['lead_status'] = 'Morno'
                else:
                    result['lead_status'] = 'Frio'
                
                if verbose:
                    print(f"✅ Score: {score}/10, Status: {result['lead_status']}")
                
                return result
            except json.JSONDecodeError as e:
                if verbose:
                    print(f"JSON parsing error: {e}")
                raise ValueError(f"Invalid JSON format: {e}")
        else:
            if verbose:
                print("No JSON found in response")
                print(f"Last 500 chars: {response_text[-500:]}")
            raise ValueError("No JSON found in response")
            
    except Exception as e:
        if verbose:
            print(f"⚠️ Error in local analysis: {e}")
            print(f"Response was: {response_text if 'response_text' in locals() else 'No response'}")
        
        # Fallback scoring based on name
        nome_lower = nome.lower() if nome else ""
        
        if 'pintura eletrostatica' in nome_lower or 'eletrostatica' in nome_lower:
            return {"pontuacao_dor": 9, "justificativa": "Electrostatic painting company", "lead_status": "Quente"}
        elif 'pintura' in nome_lower or 'coating' in nome_lower:
            return {"pontuacao_dor": 8, "justificativa": "Painting/coating company", "lead_status": "Quente"}
        elif 'metal' in nome_lower or 'aluminio' in nome_lower:
            return {"pontuacao_dor": 7, "justificativa": "Metal industry", "lead_status": "Quente"}
        else:
            return {"pontuacao_dor": 5, "justificativa": "Potential client", "lead_status": "Morno"}

def analisar_leads_batch_local(leads_list: list, api_key: str = None, batch_size: int = 1, 
                              max_workers: int = 1, business_info: dict = None) -> list:
    """
    Batch analysis using local Gemma model - no API limits!
    """
    results = []
    total = len(leads_list)
    
    print(f"\n{'='*60}")
    print(f"🤖 LOCAL AI Analysis for {total} leads")
    print(f"🚀 Using Gemma-3-4B-IT (no API limits!)")
    print(f"📊 Total leads to analyze: {total}")
    print(f"{'='*60}")
    
    if total == 0:
        print("⚠️ No leads to analyze!")
        return results
    
    # Process all leads
    for i, lead in enumerate(leads_list, 1):
        nome = lead.get('nome', 'Unknown')
        if nome and len(nome) > 30:
            nome = nome[:27] + "..."
        
        print(f"🔍 Analyzing lead {i}/{total}: {nome}...", end="", flush=True)
        
        try:
            result = analisar_lead_local(lead, api_key, business_info, verbose=False)
            results.append(result)
        except Exception as e:
            print(f"\n❌ Error analyzing lead: {e}")
            # Add default result on error
            results.append({
                "pontuacao_dor": 5,
                "justificativa": f"Error in analysis: {str(e)[:50]}",
                "lead_status": "Morno"
            })
            continue
        
        # Show result
        score = result.get('pontuacao_dor', 5)
        status = result.get('lead_status', 'Morno')
        status_emoji = "🔥" if status == "Quente" else "🟡" if status == "Morno" else "❄️"
        print(f" {status_emoji} {status} ({score}/10)")
        
        # Small delay to prevent overheating
        if i % 10 == 0:
            time.sleep(0.1)
    
    print(f"\n{'='*60}")
    print(f"✅ Analysis complete. {len(results)} leads processed locally!")
    print(f"{'='*60}")
    
    return results

# Export for use in app
analisar_leads_batch = analisar_leads_batch_local
