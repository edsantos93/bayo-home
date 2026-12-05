"""Build every published Bayo route into a static, noindex GitHub Pages preview."""
from pathlib import Path
from urllib.parse import urlparse, urljoin
from html import escape
import hashlib
import json
import re
import sys
from bs4 import BeautifulSoup, NavigableString

ROOT=Path(__file__).resolve().parents[1]
DIST=ROOT/'dist'
BASE='https://edsantos93.github.io/bayo-home/'
VERSION='margens-alinhadas-20261205'
sys.stdout.reconfigure(encoding='utf-8')
source=json.loads((ROOT/'content/source-pages.json').read_text(encoding='utf-8'))
settings=json.loads((ROOT/'content/page-settings.json').read_text(encoding='utf-8'))
media=json.loads((ROOT/'content/media-manifest.json').read_text(encoding='utf-8'))
media_map={a['source']:a for a in media if 'path' in a}
paths={p['path']:p['slug'] for p in source}
paths.update({p['path'].rstrip('/'):p['slug'] for p in source})
approved=BeautifulSoup((ROOT/'content/home-approved.html').read_text(encoding='utf-8'),'html.parser')
audit=[]

SERVICES=[('descupinizacao-2','Descupinização','Descupinização'),('desratizacao-2','Desratização','Desratização'),
 ('desinsetizacao-2','Dedetização e desinsetização','Desinsetização'),('reservatorios','Limpeza de reservatórios','Limpeza de reservatórios de água'),
 ('manejo','Manejo de fauna','Manejo'),('consultoria-sanitaria','Consultoria sanitária','Consultoria sanitária'),
 ('controle-integrado-de-pragas','Controle integrado de pragas','Controle integrado de pragas'),
 ('sanitizacao-de-ambientes','Sanitização de ambientes','Sanitização de ambientes')]

def clean_text(text):
    return re.sub(r'\s+',' ',text.replace('\u2028',' ').replace('\xa0',' ')).strip()

def link(slug,prefix=''):
    return prefix+(slug+'/' if slug else './')

def budget(label,choice='',cls='button',prefix=''):
    attr=f' data-choice="{escape(choice,quote=True)}"' if choice else ''
    return f'<a class="{cls}" href="https://wa.me/5521978734797" data-budget{attr}>{escape(label)}</a>'

def rewrite_url(url,prefix):
    if not url:return '#'
    if url.startswith('#'):return url
    parsed=urlparse(urljoin('https://bayo.com.br/',url))
    if parsed.hostname in {'bayo.com.br','www.bayo.com.br'} and not parsed.path.startswith('/wp-content/'):
        path=parsed.path.rstrip('/')
        if not path:return prefix+'./'
        if path in paths:return link(paths[path],prefix)+(('#'+parsed.fragment) if parsed.fragment else '')
    if parsed.hostname in {'api.whatsapp.com','wa.me','web.whatsapp.com'}:
        return 'https://wa.me/5521978734797'
    if url.startswith('tel:'):return 'tel:+552133513838'
    return url

def header(prefix):
    services=''.join(f'<a href="{link(slug,prefix)}">{escape(title)}</a>' for slug,title,_ in SERVICES)
    return f'''<header class="header"><div class="nav-shell">
      <a href="{prefix}./" class="logo" aria-label="Bayo, início"><img src="{prefix}assets/logo.webp" width="160" height="51" alt="Bayo"></a>
      <button class="menu-toggle" aria-expanded="false" aria-controls="navigation"><span></span><span></span><span class="sr-only">Abrir menu</span></button>
      <nav id="navigation" aria-label="Navegação principal">
      <details class="nav-dropdown"><summary>Nossas soluções</summary><div class="nav-panel"><a class="menu-overview" href="{link('nossos-servicos',prefix)}">Todas as soluções</a>{services}</div></details>
      <details class="nav-dropdown"><summary>A Bayo</summary><div class="nav-panel"><a href="{link('quem-somos',prefix)}">Quem somos</a><a href="{link('guardioes-do-equilibrio',prefix)}">Guardiões do Equilíbrio</a><a href="{link('gambayo',prefix)}">Conheça o Gambayo</a></div></details>
      <details class="nav-dropdown"><summary>Integridade</summary><div class="nav-panel"><a href="{link('portal-da-integridade-2',prefix)}">Portal da Integridade</a><a href="{link('central-de-denuncias',prefix)}">Central de Denúncias</a></div></details>
      <a href="{link('contato',prefix)}">Fale conosco</a><button class="button small" data-budget>Vamos conversar</button>
      </nav></div></header>'''

def footer(prefix):
    return f'''<footer><div class="footer-main"><a class="logo" href="{prefix}./" aria-label="Bayo, voltar ao início"><img src="{prefix}assets/logo.webp" width="160" height="51" alt="Bayo"></a><p>Guardiões do<br> Equilíbrio Natural.</p><div><span>FALE COM A GENTE</span><a href="mailto:vendas@bayo.com.br">vendas@bayo.com.br</a><a href="tel:+552133513838">(21) 3351-3838</a><a href="https://wa.me/5521978734797" target="_blank" rel="noopener noreferrer">(21) 97873-4797</a></div><div><span>ENCONTRE A BAYO</span><p>Rua Aiera, 104 · Vila Kosmos<br> Rio de Janeiro · RJ</p><a href="{link('quem-somos',prefix)}">Quem somos</a><a href="{link('portal-da-integridade-2',prefix)}">Portal da Integridade</a><a href="{link('mapa-do-site',prefix)}">Todas as páginas</a></div></div><div class="footer-bottom"><span>© 2026 Bayo</span><div><a href="{link('politica-de-privacidade',prefix)}">Privacidade</a><a href="{link('politica-de-cookies',prefix)}">Cookies</a><a href="{link('central-de-denuncias',prefix)}">Canal de denúncias</a></div><span>Proposta de nova experiência</span></div></footer>'''

def dialog(prefix):
    element=BeautifulSoup(str(approved.select_one('#budget-dialog')),'html.parser')
    select=element.select_one('select')
    if not any(o.get_text()=='Sanitização de ambientes' for o in select.select('option')):
        option=element.new_tag('option');option.string='Sanitização de ambientes';select.append(option)
    return str(element)

def floating():
    return str(approved.select_one('.whatsapp-float'))

def contact_band(choice='',title='Vamos cuidar do seu ambiente?'):
    return f'''<section class="contact-band"><div><p class="eyebrow light">O CUIDADO COMEÇA PELA CONVERSA</p><h2>{escape(title)}</h2></div><div><p>Conte sobre o seu espaço.<br> A equipe ajuda você a entender o próximo passo.</p>{budget('Solicitar uma avaliação',choice,'button lime')}<a href="tel:+552133513838" class="contact-phone">Ou ligue: (21) 3351-3838</a></div></section>'''

def cards(items,prefix='../'):
    html='<div class="page-card-grid">'
    for slug in items:
        cfg=settings[slug]
        image=cfg.get('image','assets/nature.webp')
        html+=f'<article class="page-card"><a href="{link(slug,prefix)}"><img src="{prefix}{image}" width="800" height="540" alt="" loading="lazy"><div><p class="eyebrow">{escape(cfg["label"])}</p><h3>{escape(cfg["h1"])}</h3><p>{escape(cfg["lead"])}</p><span class="text-link">Conhecer a solução</span></div></a></article>'
    return html+'</div>'

ALLOWED={'p','br','strong','b','em','i','a','ul','ol','li','h2','h3','h4','blockquote','table','thead','tbody','tr','td','th','sup','sub'}
def sanitize(fragment,prefix='../'):
    soup=BeautifulSoup(fragment,'html.parser')
    for tag in list(soup.find_all()):
        if tag.name in {'script','style','iframe','form','input','textarea','select','button','img','svg','noscript','video','source'}:
            tag.decompose()
    for tag in list(soup.find_all()):
        if tag.name=='h1':tag.name='h2'
        if tag.name not in ALLOWED:
            tag.unwrap();continue
        href=tag.get('href') if tag.name=='a' else None
        tag.attrs={}
        if href:
            tag['href']=rewrite_url(href,prefix)
            if tag['href'].startswith(('http://','https://')):
                tag['target']='_blank';tag['rel']='noopener noreferrer'
        if tag.name.startswith('h') and len(clean_text(tag.get_text()))>180:
            tag.name='p'
    for empty in list(soup.find_all(['p','h2','h3','h4'])):
        if not clean_text(empty.get_text()):empty.decompose()
    return str(soup).strip()

COMMON_END={'orçamentos','nossas','certificações','contatos','nossa localização'}
def extract(record):
    soup=BeautifulSoup(record['content_html'],'html.parser')
    blocks=[];images=[];videos=[];seen=set();omissions=[];ended=False
    widgets=soup.select('[data-widget_type]')
    for widget in widgets:
        kind=widget['data-widget_type'].split('.')[0]
        container=widget.select_one('.elementor-widget-container') or widget
        text=clean_text(container.get_text(' ',strip=True))
        for image in container.select('img[src]'):
            asset=media_map.get(image['src'])
            if asset and asset['path'] not in [a['path'] for a in images]:
                images.append({**asset,'alt':image.get('alt',''),'after_footer':ended})
        for video in container.select('video[src],source[src]'):
            asset=media_map.get(video['src'])
            if asset and asset['path'] not in [a['path'] for a in videos]:videos.append(asset)
        if kind=='heading' and text.casefold() in COMMON_END:
            ended=True
        if ended:
            if text:omissions.append({'reason':'shared_contact_or_certification_section','text':text})
            continue
        if kind in {'heading','text-editor','image-box','icon-list','testimonial-carousel'}:
            if not text:continue
            if re.match(r'^\d{2}\s*/',text):
                omissions.append({'reason':'decorative_section_label','text':text});continue
            if text in seen:
                omissions.append({'reason':'duplicated_responsive_content','text':text});continue
            seen.add(text)
            if kind=='heading':
                heading=container.select_one('h1,h2,h3,h4,h5,h6,p')
                if not heading:continue
                if re.match(r'^\d{2}\s*/',text):continue
                if heading.name=='p':
                    blocks.append({'kind':'intro','html':'<p>'+escape(text)+'</p>','text':text})
                elif len(text)>180:
                    blocks.append({'kind':'text','html':'<p>'+escape(text)+'</p>','text':text})
                else:
                    blocks.append({'kind':'heading','html':'<h2>'+escape(text)+'</h2>','text':text})
            else:
                fragment=sanitize(str(container))
                if kind=='icon-list':
                    fragment='<ul>'+''.join('<li>'+escape(clean_text(li.get_text(' ',strip=True)))+'</li>' for li in container.select('li'))+'</ul>'
                if fragment:blocks.append({'kind':'text','html':fragment,'text':text})
        elif kind=='button':
            anchor=container.select_one('a[href]')
            if anchor and text and text not in seen:
                href=rewrite_url(anchor['href'],'../')
                if '/wp-content/' not in href:
                    blocks.append({'kind':'link','html':f'<p><a class="text-link" href="{escape(href,quote=True)}">{escape(text)}</a></p>','text':text})
                    seen.add(text)
    # Correct a verified cross-service copy/paste error without republishing a rodenticide recommendation for termites.
    if record['slug']=='descupinizacao-2':
        found=False;new=[]
        for block in blocks:
            if 'raticida' in block['text'].lower():
                found=True
                omissions.append({'reason':'cross_service_rodenticide_copy_error','text':block['text']})
                new.append({'kind':'text','html':'<p>Tratamentos complementares e medidas de adequação do ambiente são definidos após a avaliação técnica da infestação.</p>','text':'Tratamentos complementares e medidas de adequação do ambiente são definidos após a avaliação técnica da infestação.'})
                continue
            if found and not block['kind']=='heading' and any(t in block['text'] for t in ['Ninheiras ativas','Tocas identificadas','áreas de passagem frequente','critérios rigorosos de segurança','vedação de tocas']):
                omissions.append({'reason':'cross_service_rodenticide_copy_error','text':block['text']});continue
            if found and block['kind']=='heading':found=False
            new.append(block)
        blocks=new
    return {'blocks':blocks,'images':images,'videos':videos,'omissions':omissions}

def image_tag(asset,prefix='../',alt='Ilustração institucional da Bayo',cls=''):
    return f'<img class="{cls}" src="{prefix}{asset["path"]}" width="{asset.get("width",800)}" height="{asset.get("height",600)}" alt="{escape(asset.get("alt") or alt,quote=True)}" loading="lazy">'

def gallery(data,slug,prefix='../'):
    images=[];records=[]
    for image in data['images']:
        name=image['public_source'].lower()
        if any(token in name for token in ['logo_','cropped-logo','favicon','folha.png']):continue
        if 'certifica' in name or 'ibama' in name or 'do_bayo' in name:
            records.append(image)
        elif not image['after_footer']:
            images.append(image)
    html=''
    if images:
        html+='<section class="article-gallery" aria-label="Imagens e ilustrações da Bayo">'
        for image in images:
            html+='<figure>'+image_tag(image,prefix)+'</figure>'
        html+='</section>'
    if data['videos']:
        for video in data['videos']:
            html+=f'<figure class="article-video"><video controls preload="metadata" src="{prefix}{video["path"]}"></video><figcaption>Vídeo institucional da Bayo.</figcaption></figure>'
    if records:
        html+='<details class="institutional-records"><summary>Documentos e referências institucionais</summary><p>Materiais divulgados pela Bayo. Consulte a equipe para solicitar a documentação atualizada e confirmar sua aplicação ao serviço.</p><div class="records-grid">'
        for image in records:
            html+=f'<a href="{prefix}{image["path"]}" target="_blank" rel="noopener noreferrer">'+image_tag(image,prefix,'Documento ou referência institucional publicado pela Bayo')+'</a>'
        html+='</div></details>'
    return html

def contact_form(prefix):
    options=''.join(f'<option>{escape(choice)}</option>' for choice in ['Ainda preciso de orientação']+[s[2] for s in SERVICES])
    return f'''<section class="contact-page-grid page-shell"><div><p class="eyebrow">FALE DIRETAMENTE COM A EQUIPE</p><h2>Como podemos<br><em>cuidar do seu espaço?</em></h2><p>Escolha o serviço e o ambiente para preparar sua conversa no WhatsApp.</p><a class="contact-page-phone" href="tel:+552133513838">(21) 3351-3838</a><a href="https://wa.me/5521978734797">WhatsApp: (21) 97873-4797</a><a href="mailto:vendas@bayo.com.br">vendas@bayo.com.br</a><address>Rua Aiera, 104 · Vila Kosmos<br>Rio de Janeiro · RJ</address></div><form class="inline-contact" data-inline-contact><label for="contact-service">Qual serviço você procura?</label><select id="contact-service" name="servico">{options}</select><label for="contact-environment">Para qual ambiente?</label><select id="contact-environment" name="ambiente"><option>Minha residência</option><option>Minha empresa</option></select><label for="contact-message">Conte um pouco sobre sua necessidade <span>(opcional)</span></label><textarea id="contact-message" name="mensagem" rows="4" maxlength="1200" placeholder="Tipo de situação, bairro e melhor forma de atendimento."></textarea><button class="button full" type="submit">Continuar no WhatsApp</button><p class="form-privacy">A mensagem será preparada no WhatsApp. Você confere e decide se deseja enviá-la. Esta prévia não envia formulários a um servidor.</p></form></section>'''

def article(data,cfg,record):
    sections=[];current=[];toc=[];count=0
    for block in data['blocks']:
        if block['kind']=='heading':
            if current:sections.append(''.join(current));current=[]
            count+=1;ident='conteudo-'+str(count)
            toc.append((ident,block['text']))
            current.append(f'<h2 id="{ident}">{escape(block["text"])}</h2>')
        else:current.append(block['html'])
    if current:sections.append(''.join(current))
    rendered=''
    for index,section in enumerate(sections):
        rendered+='<section class="article-section">'+section+'</section>'
        if index==1 and len(sections)>3 and cfg['group']=='service':
            rendered+='<div class="article-cta"><p>Seu ambiente merece uma avaliação própria.</p>'+budget('Conversar sobre este serviço',cfg.get('service',''),'button')+'</div>'
    if cfg['group']=='service':
        rendered='<div class="service-overview"><p class="eyebrow">AVALIAÇÃO, ORIENTAÇÃO E ACOMPANHAMENTO</p><p>Informe o tipo de ambiente, a localização e o que você encontrou. A equipe define as possibilidades e os cuidados de acordo com a situação.</p></div>'+rendered
    if record['slug']=='sanitizacao-de-ambientes':
        rendered='<div class="editorial-note"><strong>Sobre as orientações institucionais</strong><p>Esta página preserva materiais publicados pela Bayo no contexto da COVID-19. Para orientações de saúde atuais e indicação do serviço, converse com a equipe e consulte as autoridades de saúde.</p></div>'+rendered
    if cfg['group']=='legal':
        rendered='<div class="editorial-note"><strong>Documento institucional e privacidade desta apresentação</strong><p>O texto abaixo foi publicado pela Bayo para o site oficial. Nesta prévia do GitHub Pages não há analytics, publicidade ou cookies de rastreamento; os contatos comerciais continuam no WhatsApp, por telefone ou e-mail. Relatos são enviados somente no canal oficial.</p></div>'+rendered
    if cfg['group']=='report':
        rendered+='<section class="official-channel"><p class="eyebrow">ENCAMINHE SEU RELATO</p><h2>Use o canal oficial da Bayo.</h2><p>Para preservar o fluxo institucional de recebimento e tratamento, o envio do relato acontece no site oficial. Esta apresentação não coleta nem armazena denúncias.</p><a class="button" href="https://bayo.com.br/central-de-denuncias/" target="_blank" rel="noopener noreferrer">Acessar o envio oficial de relato</a></section>'
    if cfg['group']=='document':
        rendered='<p>Consulte a publicação disponibilizada pela Bayo. Para informações e documentos atuais, fale com a equipe.</p>'+rendered
    rendered+=gallery(data,record['slug'])
    sidebar='<aside class="page-sidebar">'
    if toc:
        sidebar+='<p class="eyebrow">NESTA PÁGINA</p><nav aria-label="Conteúdo desta página">'+''.join(f'<a href="#{ident}">{escape(text)}</a>' for ident,text in toc)+'</nav>'
    if cfg['group'] not in {'report','legal','integrity'}:
        sidebar+='<div class="sidebar-contact"><span class="brand-symbol" aria-hidden="true">✳</span><h2>Vamos entender<br><em>seu ambiente?</em></h2><p>O cuidado começa com uma conversa.</p>'+budget('Falar com a equipe',cfg.get('service',''),'button full')+'<a href="tel:+552133513838">(21) 3351-3838</a></div>'
    else:
        sidebar+='<div class="sidebar-contact"><h2>Ética e<br><em>transparência.</em></h2><a href="../portal-da-integridade-2/">Portal da Integridade</a><a href="../central-de-denuncias/">Central de Denúncias</a><a href="../politica-de-privacidade/">Privacidade</a></div>'
    sidebar+='</aside>'
    return '<div class="page-shell reading-layout"><article class="page-article">'+rendered+'</article>'+sidebar+'</div>'

def head(cfg,path,prefix):
    title=cfg['h1']+' | Bayo'
    schema={'@context':'https://schema.org','@type':'WebPage','name':cfg['h1'],'url':BASE+path.lstrip('/'),
      'description':cfg['description'],'inLanguage':'pt-BR','isPartOf':{'@type':'WebSite','name':'Bayo','url':BASE}}
    if cfg.get('service'):
        schema['mainEntity']={'@type':'Service','name':cfg['service'],'serviceType':cfg['h1'],
          'provider':{'@type':'Organization','name':'Bayo','url':'https://bayo.com.br/','telephone':'+552133513838'},
          'areaServed':{'@type':'City','name':'Rio de Janeiro'}}
    breadcrumbs={'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[
      {'@type':'ListItem','position':1,'name':'Início','item':BASE},{'@type':'ListItem','position':2,'name':cfg['h1'],'item':BASE+path.lstrip('/')}]}
    return f'''<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow,noarchive"><meta name="googlebot" content="noindex,nofollow,noarchive"><meta name="theme-color" content="#173f35"><title>{escape(title)}</title><meta name="description" content="{escape(cfg['description'],quote=True)}"><link rel="canonical" href="{BASE+path.lstrip('/')}"><meta property="og:type" content="website"><meta property="og:locale" content="pt_BR"><meta property="og:title" content="{escape(title,quote=True)}"><meta property="og:description" content="{escape(cfg['description'],quote=True)}"><meta property="og:url" content="{BASE+path.lstrip('/')}"><meta property="og:image" content="{BASE+cfg.get('image','assets/hero.webp')}"><meta name="twitter:card" content="summary_large_image"><link rel="icon" href="{prefix}assets/favicon.png"><link rel="preload" href="{prefix}assets/dm-sans.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="{prefix}styles.css?v={VERSION}"><link rel="stylesheet" href="{prefix}pages.css?v={VERSION}"><script src="{prefix}app.js?v={VERSION}" defer></script><script type="application/ld+json">{json.dumps(schema,ensure_ascii=False).replace('</','<\\/')}</script><script type="application/ld+json">{json.dumps(breadcrumbs,ensure_ascii=False)}</script></head>'''

def hero(cfg,prefix='../'):
    photo=''
    if cfg.get('image'):
        photo=f'<figure class="page-hero-photo"><img src="{prefix}{cfg["image"]}" width="1200" height="900" alt="{escape(cfg.get("image_alt","Ambiente e cuidado Bayo, imagem ilustrativa"),quote=True)}" fetchpriority="high"><figcaption>Guardiões do Equilíbrio Natural.</figcaption></figure>'
    action=''
    if cfg['group']=='report':action='<a class="button lime" href="https://bayo.com.br/central-de-denuncias/" target="_blank" rel="noopener noreferrer">Acessar canal oficial</a>'
    elif cfg['group']=='integrity':action='<a class="button lime" href="../central-de-denuncias/">Conhecer o canal de denúncias</a>'
    elif cfg['group'] not in {'legal','thanks','document'}:action=budget('Solicitar uma avaliação',cfg.get('service',''),'button lime')
    cls='page-hero' + (' text-hero' if not photo else '')
    heading=escape(cfg['h1']).replace('Rio de Janeiro','<em class="keep-together">Rio de Janeiro</em>')
    return f'<div class="page-shell breadcrumbs"><nav aria-label="Caminho da página"><a href="{prefix}./">Início</a><span aria-hidden="true">/</span><span>{escape(cfg["label"])}</span></nav></div><section class="{cls}"><div class="page-hero-copy"><p class="eyebrow light">{escape(cfg["label"])}</p><h1>{heading}</h1><p>{escape(cfg["lead"])}</p><div class="page-hero-actions">{action}</div></div>{photo}</section>'

page_records=[]
for record in source:
    if record['path']=='/':continue
    slug=record['slug'];cfg=settings[slug].copy();data=extract(record)
    if cfg['group']=='mascot' and data['images']:
        cfg['image']=data['images'][0]['path'];cfg['image_alt']='Gambayo, o mascote da Bayo';cfg['mascot']=True
    main=hero(cfg)
    if cfg['group']=='contact':
        main+=contact_form('../')
    elif cfg['group']=='services':
        main+='<section class="page-shell page-section"><p class="eyebrow">ENCONTRE A SOLUÇÃO</p><h2>Um cuidado para cada necessidade.</h2>'+cards([s[0] for s in SERVICES])+'</section>'
    elif cfg['group']=='about':
        main+='<section class="page-shell page-section"><p class="eyebrow">CONHEÇA NOSSA ESSÊNCIA</p><h2>Pessoas, conhecimento<br><em>e equilíbrio natural.</em></h2>'+cards(['guardioes-do-equilibrio','gambayo'])+'</section>'
    elif cfg['group']=='thanks':
        main+='<section class="page-shell page-section short-content"><h2>A gente começa por você.</h2><p>Se você ainda não iniciou sua conversa, use um dos canais abaixo. Combine os detalhes e confirme o recebimento da sua solicitação diretamente com a equipe.</p>'+budget('Continuar com a Bayo','','button')+'<a class="text-link" href="../contato/">Ver todos os contatos</a></section>'+gallery(data,slug)
    elif cfg['group']=='corporate-empty':
        main+='<section class="page-shell page-section"><p class="eyebrow">PROTEÇÃO PARA O SEU NEGÓCIO</p><h2>Uma visão completa da sua operação.</h2><p class="section-lead">Controle de pragas, higienização e orientação técnica começam pelo entendimento das necessidades do local. Conheça as soluções apresentadas pela Bayo e converse sobre um plano para a sua empresa.</p>'+cards(['controle-integrado-de-pragas','consultoria-sanitaria','reservatorios'])+'<p><a class="text-link" href="../solucoes-inteligentes-em-controle-de-vetores-e-higienizacao/">Conheça as soluções de controle de vetores e higienização</a></p></section>'
    else:main+=article(data,cfg,record)
    if cfg['group']=='service':
        related=[s[0] for s in SERVICES if s[0]!=slug and s[2]!=cfg.get('service')][:3]
        main+='<section class="page-shell page-section related-section"><p class="eyebrow">OUTRAS SOLUÇÕES</p><h2>O cuidado pode ir além.</h2>'+cards(related)+'</section>'
    if cfg['group'] not in {'legal','report','integrity'}:main+=contact_band(cfg.get('service',''))
    html='<!doctype html><html lang="pt-BR">'+head(cfg,record['path'],'../')+'<body class="internal-page '+cfg['group']+'-page"><a class="skip" href="#conteudo">Pular para o conteúdo</a>'+header('../')+'<main id="conteudo">'+main+'</main>'+footer('../')+floating()+dialog('../')+'</body></html>'
    output=DIST/slug/'index.html';output.parent.mkdir(parents=True,exist_ok=True);output.write_text(html,encoding='utf-8')
    audit.append({'id':record['id'],'source':record['source_url'],'route':record['path'],'group':cfg['group'],
      'h1':cfg['h1'],'source_words':len(clean_text(BeautifulSoup(record['content_html'],'html.parser').get_text(' ',strip=True)).split()),
      'retained_content_words':sum(len(b['text'].split()) for b in data['blocks']),'omissions':data['omissions']})
    page_records.append({'slug':slug,'route':record['path'],'title':cfg['h1'],'group':cfg['group']})

# Retain the approved home body and its two-line headline, replacing only shared navigation and page links.
home=BeautifulSoup((ROOT/'content/home-approved.html').read_text(encoding='utf-8'),'html.parser')
home.select_one('header').replace_with(BeautifulSoup(header(''),'html.parser'))
home.select_one('footer').replace_with(BeautifulSoup(footer(''),'html.parser'))
home.select_one('#budget-dialog').replace_with(BeautifulSoup(dialog(''),'html.parser'))
for element in home.select('a[href]'):
    element['href']=rewrite_url(element['href'],'')
home_targets=['controle-integrado-de-pragas','desinsetizacao-2','desratizacao-2','descupinizacao-2','reservatorios','manejo','consultoria-sanitaria']
for panel,slug in zip(home.select('.service-content'),home_targets):
    anchor=home.new_tag('a',href=link(slug));anchor['class']='inline-action service-page-link';anchor.string='Conhecer o serviço';panel.append(anchor)
for element in home.select('script[src],link[rel=stylesheet]'):
    if element.get('src'):element['src']='app.js?v='+VERSION
    else:element['href']='styles.css?v='+VERSION
extra=home.new_tag('link',rel='stylesheet',href='pages.css?v='+VERSION);home.head.append(extra)
home.select_one('meta[name=robots]')['content']='noindex,nofollow,noarchive'
for name in ['googlebot']:
    tag=home.new_tag('meta',attrs={'name':name,'content':'noindex,nofollow,noarchive'});home.head.append(tag)
canonical=home.new_tag('link',rel='canonical',href=BASE);home.head.append(canonical)
(DIST/'index.html').write_text(str(home),encoding='utf-8')

# Human-readable inventory makes every old route reachable, without merging or redirecting originals.
cfg={'h1':'Todas as páginas da Bayo','label':'Encontre seu caminho','description':'Explore todas as páginas de serviços, conteúdo institucional, materiais e políticas da Bayo nesta apresentação.','lead':'Todos os caminhos para conhecer a Bayo.','group':'directory'}
groups={'service':'Serviços e conteúdos técnicos','services':'Soluções','about':'Sobre a Bayo','institutional':'Nossa essência','mascot':'Gambayo','integrity':'Integridade','report':'Canais de denúncias','contact':'Contato','legal':'Políticas institucionais','thanks':'Agradecimento','document':'Materiais institucionais','legacyhome':'Apresentação institucional','corporate':'Soluções empresariais','corporate-empty':'Controle de pragas para empresas'}
directory='<section class="page-shell page-section directory"><p><a class="text-link" href="../">Home</a></p>'
for group,label in groups.items():
    records=[r for r in page_records if r['group']==group]
    if records:directory+='<section><h2>'+label+'</h2><ul>'+''.join(f'<li><a href="../{r["slug"]}/">{escape(r["title"])}</a><span>{escape(r["route"])}</span></li>' for r in records)+'</ul></section>'
directory+='</section>'
output=DIST/'mapa-do-site/index.html';output.parent.mkdir(exist_ok=True)
output.write_text('<!doctype html><html lang="pt-BR">'+head(cfg,'/mapa-do-site/','../')+'<body class="internal-page"><a class="skip" href="#conteudo">Pular para o conteúdo</a>'+header('../')+'<main id="conteudo">'+hero(cfg)+directory+'</main>'+footer('../')+dialog('../')+'</body></html>',encoding='utf-8')

(ROOT/'content/migration-audit.json').write_text(json.dumps({'source_total':31,'original_routes_built':31,'added_directory':'/mapa-do-site/','pages':audit},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(ROOT/'content/page-catalog.json').write_text(json.dumps(page_records,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Built approved home +',len(page_records),'original inner routes + complete page directory.')
