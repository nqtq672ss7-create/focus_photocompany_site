import os
import unittest
import html.parser

class SiteIntegrityTest(unittest.TestCase):
    def test_cname_configuration(self):
        cname_path = os.path.join(os.path.dirname(__file__), 'CNAME')
        self.assertTrue(os.path.exists(cname_path), 'CNAME file must exist')
        with open(cname_path) as f:
            domain = f.read().strip()
        self.assertEqual(domain, 'focus-photocompany.ru', f'Unexpected domain: {domain}')

    def test_html_and_meta_theme(self):
        html_path = os.path.join(os.path.dirname(__file__), 'index.html')
        self.assertTrue(os.path.exists(html_path), 'index.html must exist')
        with open(html_path) as f:
            content = f.read()
        
        # Must have dark theme-color and dark color-scheme to prevent mobile white flash
        self.assertIn('<meta name="color-scheme" content="dark">', content)
        self.assertIn('<meta name="theme-color" content="#0c0d11">', content)
        
        # Must not contain banned liveDotPulse or reviews-trust-badge__live-dot in reviews badge
        self.assertNotIn('reviews-trust-badge__live-dot', content)
        self.assertNotIn('Смотреть профиль на Яндекс Картах', content)
        self.assertNotIn('reviews-yandex-badge', content)
        self.assertNotIn('15 минут', content)
        self.assertIn('в течение дня', content)
        
        # HTML must parse without errors
        parser = html.parser.HTMLParser()
        parser.feed(content)

    def test_css_mobile_responsiveness(self):
        css_path = os.path.join(os.path.dirname(__file__), 'style.css')
        self.assertTrue(os.path.exists(css_path), 'style.css must exist')
        with open(css_path) as f:
            css = f.read()
        
        # Check that about section Bento architecture and styles exist
        self.assertIn('.about-clean {', css)
        self.assertIn('.ac-bento-grid {', css)
        self.assertIn('display: none !important;', css)
        
        # Check cursor glow and luxury scroll progress bar styles
        self.assertIn('.btn-cursor-glow', css)
        self.assertIn('.scroll-progress-bar', css)
        
        # Check reviews badge hidden on mobile
        self.assertIn('.reviews-trust-badge,', css)
        
        # Check that input font-size is 16px to prevent iOS Safari auto-zoom
        self.assertIn('font-size: 16px !important;', css)
        
        # Check review card mobile wrapping and location pill unwrapped styling
        self.assertIn('.contact-pill__val--sm {', css)
        self.assertIn('white-space: normal !important;', css)

    def test_calculator_structure(self):
        html_path = os.path.join(os.path.dirname(__file__), 'index.html')
        with open(html_path) as f:
            content = f.read()
        
        # 2-package Interactive Estimate Calculator section must exist
        self.assertTrue('<section id="calculator"' in content or 'id="calculator"' in content)
        self.assertIn('arh-calc-section', content)
        self.assertIn('arh-calc-container', content)
        self.assertIn('arhShootType', content)
        self.assertIn('arhFrames', content)
        self.assertIn('max="200"', content)
        self.assertIn('arhLightNatural', content)
        self.assertIn('arhLightArtificial', content)
        self.assertIn('arhSpecLight', content)
        self.assertIn('arhCostTop', content)
        self.assertIn('arhCostBottom', content)
        self.assertIn('arhTgBtn', content)
        self.assertIn('arhCity', content)
        
        # User requirement: x3 multiplier, remove duplicate labels, lime accent card
        self.assertNotIn('×4 Премиум', content)
        self.assertNotIn('x4 Премиум', content)
        self.assertNotIn('х4 Премиум', content)
        self.assertNotIn('×3 Премиум', content)
        self.assertNotIn('>Базовый</span>', content)
        self.assertIn('arh-lighting-card__badge--lime', content)
        self.assertIn('>×3<', content)
        self.assertIn('arh-lighting-card--premium', content)
        self.assertIn('lightMultiplier = isArtificial ? 3 : 1', content)
        self.assertIn('arh-package-list', content)
        self.assertIn('Выезд 2-х фотографов', content)
        self.assertIn('1 фотограф', content)
        self.assertIn('Profoto', content)
        
        # Pricing benchmark: minimum photo price 1100 ₽
        self.assertIn('basePerFrame: 1100', content)
        self.assertIn('от 22 000 ₽', content)
        self.assertNotIn('basePerFrame: 700', content)
        
        # Professional wording in Contacts section
        self.assertIn('ОБСУДИМ ВАШ', content)
        self.assertIn('ПРОЕКТ', content)
        self.assertNotIn('contactsTitle2: \'КРАСИВЫЙ ВИЗУАЛ\'', content)
        
        # Legal requisites
        self.assertIn('ИП Авалян Р.А.', content)
        
        # Anti-slop checks for calculator
        self.assertNotIn('01 ·', content)
        self.assertNotIn('///', content)

    def test_seo_and_conversion_integrity(self):
        root = os.path.dirname(__file__)
        
        # 1. robots.txt
        robots_path = os.path.join(root, 'robots.txt')
        self.assertTrue(os.path.exists(robots_path), 'robots.txt must exist')
        with open(robots_path) as f:
            robots = f.read()
        self.assertIn('User-agent: *', robots)
        self.assertIn('Sitemap: https://focus-photocompany.ru/sitemap.xml', robots)

        # 2. sitemap.xml
        sitemap_path = os.path.join(root, 'sitemap.xml')
        self.assertTrue(os.path.exists(sitemap_path), 'sitemap.xml must exist')
        with open(sitemap_path) as f:
            sitemap = f.read()
        self.assertIn('<loc>https://focus-photocompany.ru/</loc>', sitemap)
        self.assertIn('urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"', sitemap)

        # 3. site.webmanifest
        manifest_path = os.path.join(root, 'site.webmanifest')
        self.assertTrue(os.path.exists(manifest_path), 'site.webmanifest must exist')
        import json
        with open(manifest_path) as f:
            manifest = json.load(f)
        self.assertEqual(manifest.get('name'), 'ФОКУС — Фотокомпания')

        # 4. index.html SEO, PillNav, About & Dispatcher
        html_path = os.path.join(root, 'index.html')
        with open(html_path) as f:
            html = f.read()
        # meta keywords removed per SEO best practices (not used by Yandex/Google)
        self.assertNotIn('<meta name="keywords"', html)
        self.assertIn('application/ld+json', html)
        self.assertIn('PhotographyBusiness', html)
        self.assertNotIn('AggregateRating', html) # No fabricated reviews schema
        
        # Contacts & Domain hygiene
        self.assertIn('https://max.ru/se15263592_bot', html)  # Real MAX bot link
        self.assertNotIn('info@focus-photo.ru', html) # Must be info@focus-photocompany.ru
        self.assertNotIn('focus-photo.ru', html)

        # Process standards block removed per user request
        self.assertNotIn('process-standards-section', html)
        self.assertNotIn('КАК МЫ РАБОТАЕМ:', html)
        self.assertIn('arhCity', html)
        
        # Visual FAQ section removed, FAQPage JSON-LD enabled for GEO / AI Search
        self.assertIn('FAQPage', html)
        self.assertNotIn('id="faq"', html)
        
        # Streamlined PillNav: 3 links + green signature CTA pill
        self.assertIn('nav-panel__cta', html)
        self.assertIn('ОБСУДИТЬ', html)
        
        # User requirement: streamlined services (no srv-badges, no srv-consult box)
        self.assertNotIn('class="srv-badges"', html)
        self.assertNotIn('class="srv-consult ', html)

        # User requirement: Hotels service starting price updated to 15000
        self.assertIn('от 15 000 ₽', html)
        self.assertNotIn('от 50 000 ₽', html)
        self.assertIn('"price": "15000"', html)
        
        # User requirement: lightweight mobile hero video stream
        self.assertIn('assets/focus-hero-mobile.mp4', html)
        self.assertIn('assets/focus-hero-mobile.mp4', html)
        self.assertIn('tryPlayHero', html)
        
        # User requirement: clean contacts studio address without overflowing suffix
        self.assertIn(
            "contactsCard3Address: 'г. Москва, ул. Нижегородская, 74; г. Анапа, Пионерский проспект, 47'",
            html,
        )
        self.assertIn(
            "contactsCard3Address: 'Moscow, Nizhegorodskaya St 74; Anapa, Pionerskiy Prospekt 47'",
            html,
        )
        
        # User requirement: non-blocking showcase media
        self.assertIn('preload="none"', html)
        
        # User requirement: format dropdown instead of bulky chips
        self.assertIn('formatDropdown', html)
        self.assertIn('format-dropdown', html)
        
        # User requirement: non-wrapping phone digits for Ekaterina
        self.assertIn('u-nowrap', html)
        self.assertIn('+7 (929) 850-85-03', html)
        
        # Professional B2B positioning in Hero & About sections
        self.assertIn('создаём визуальный образ', html.lower())
        self.assertIn('вашего бизнеса.', html.lower())
        self.assertIn('продакшн-компания', html.lower())
        self.assertNotIn('молодая', html.lower())
        self.assertNotIn('российская фотокомпания из анапы', html.lower())
        
        self.assertIn('id="leadHandoffModal"', html)
        self.assertIn('FocusLeadDispatcher', html)
        self.assertIn('floating-contact-pill', html)
        self.assertIn('ИП Авалян Руслан Артурович', html)

        # Primary Geo-Targeting: Anapa & Krasnodar Krai
        self.assertIn('<meta name="geo.region" content="RU-KDA">', html)
        self.assertIn('<meta name="geo.placename" content="Анапа">', html)
        self.assertIn('"addressLocality": "Анапа"', html)
        self.assertIn('"addressRegion": "Краснодарский край"', html)

        # User Design Laws anti-slop checks
        self.assertNotIn('>01 Интерьеры<', html)
        self.assertNotIn('>02 Отели<', html)
        self.assertNotIn('contactsChipInteriors: \'01', html)
        self.assertNotIn('contactsChipHotels: \'02', html)

    def test_advanced_seo_and_crawler_integrity(self):
        root = os.path.dirname(__file__)

        # 1. robots.txt crawler directives
        with open(os.path.join(root, 'robots.txt'), 'r', encoding='utf-8') as f:
            robots = f.read()
        self.assertIn('User-agent: Googlebot', robots)
        self.assertIn('User-agent: Yandex', robots)
        self.assertIn('User-agent: Googlebot-Image', robots)
        self.assertIn('User-agent: YandexImages', robots)
        self.assertIn('Allow: /assets/', robots)
        self.assertIn('Clean-param: utm_source', robots)
        self.assertIn('Host: https://focus-photocompany.ru', robots)

        # 2. sitemap.xml freshness and schema
        with open(os.path.join(root, 'sitemap.xml'), 'r', encoding='utf-8') as f:
            sitemap = f.read()
        self.assertIn('<lastmod>2026-12-02</lastmod>', sitemap)
        self.assertIn('xmlns:image="http://www.google.com/schemas/sitemap-image/1.1"', sitemap)
        self.assertIn('og-image.jpg', sitemap)
        self.assertIn('interyernaya-fotosemka-anapa.html', sitemap)
        self.assertIn('fotosemka-oteley-anapa.html', sitemap)

        # 3. 404.html existence and noindex
        f404_path = os.path.join(root, '404.html')
        self.assertTrue(os.path.exists(f404_path), '404.html must exist to prevent soft 404')
        with open(f404_path, 'r', encoding='utf-8') as f:
            f404 = f.read()
        self.assertIn('<meta name="robots" content="noindex, follow">', f404)

        # 4. Social OpenGraph 1200x630 assets
        og_jpg = os.path.join(root, 'assets', 'og-image.jpg')
        self.assertTrue(os.path.exists(og_jpg), 'assets/og-image.jpg must exist')

        # 5. Exact H1 count in index.html (Strictly ONE H1)
        with open(os.path.join(root, 'index.html'), 'r', encoding='utf-8') as f:
            index_html = f.read()
        import re
        h1_matches = re.findall(r'<h1[^>]*>(.*?)</h1>', index_html, re.DOTALL | re.IGNORECASE)
        self.assertEqual(len(h1_matches), 1, f'Expected strictly 1 H1 tag, found {len(h1_matches)}')
        self.assertIn('ФОКУС', h1_matches[0])

        # 6. Crawler directives & HTTPS upgrades in index.html
        self.assertIn('<meta name="robots" content="index, follow', index_html)
        self.assertIn('<meta name="googlebot" content="index, follow', index_html)
        self.assertIn('<meta name="yandex" content="index, follow">', index_html)
        self.assertIn('<meta http-equiv="Content-Security-Policy" content="upgrade-insecure-requests">', index_html)
        self.assertIn('og:image:width" content="1200"', index_html)
        self.assertIn('og:image:height" content="630"', index_html)
        self.assertIn('og-focus-v4.jpg', index_html)
        self.assertIn('BreadcrumbList', index_html)
        self.assertIn('WebSite', index_html)

        # 7. Legal pages canonical and robots
        for doc in ['privacy.html', 'terms.html', 'cookies.html']:
            with open(os.path.join(root, doc), 'r', encoding='utf-8') as f:
                c = f.read()
            self.assertIn(f'<link rel="canonical" href="https://focus-photocompany.ru/{doc}">', c)
            self.assertIn('<meta name="robots" content="index, follow">', c)
            self.assertIn('<meta http-equiv="Content-Security-Policy" content="upgrade-insecure-requests">', c)

        # 8. Requisites anchor in privacy.html
        with open(os.path.join(root, 'privacy.html'), 'r', encoding='utf-8') as f:
            privacy_c = f.read()
        self.assertIn('id="requisites"', privacy_c)

        # 9. Server security and HSTS
        with open(os.path.join(root, 'serve.py'), 'r', encoding='utf-8') as f:
            serve_c = f.read()
        self.assertIn('Strict-Transport-Security', serve_c)
        self.assertIn('404.html', serve_c)

    def test_projects_pages_integrity(self):
        root = os.path.dirname(__file__)
        with open(os.path.join(root, 'index.html'), 'r', encoding='utf-8') as f:
            index_html = f.read()
        self.assertIn('href="projects.html"', index_html)
        self.assertIn('ПРОЕКТЫ', index_html)
        nav_block = index_html.split('<nav class="nav-panel"')[1].split('</nav>')[0]
        self.assertNotIn('ПРИМЕРЫ', nav_block)

        projects_path = os.path.join(root, 'projects.html')
        self.assertTrue(os.path.exists(projects_path), 'projects.html must exist')
        with open(projects_path, 'r', encoding='utf-8') as f:
            projects_html = f.read()
        self.assertNotIn('shato.html', projects_html)
        self.assertNotIn('Отель «Шато»', projects_html)
        self.assertIn('Отель «Старинная Анапа»', projects_html)
        self.assertFalse(os.path.exists(os.path.join(root, 'projects', 'shato.html')))

        expected_counts = {
            'more': 109,
            'brynza': 90,
            'starinnaya': 155,
            'shato-andre': 21,
            'garantiya': 24,
            'corporate': 24,
            'zenith-furshet': 25,
        }
        # Newest projects must appear before older ones
        self.assertLess(
            projects_html.index('projects/zenith-furshet.html'),
            projects_html.index('projects/more.html'),
            'Newest project must appear at the top of projects.html',
        )
        for slug, expected_count in expected_counts.items():
            self.assertIn(f'projects/{slug}.html', projects_html)
            page_path = os.path.join(root, 'projects', f'{slug}.html')
            self.assertTrue(os.path.exists(page_path), f'{page_path} must exist')
            cover_path = os.path.join(root, 'assets', 'projects', slug, 'cover.webp')
            self.assertTrue(os.path.exists(cover_path), f'{cover_path} must exist')
            with open(page_path, 'r', encoding='utf-8') as pf:
                p_html = pf.read()
            self.assertNotIn('shato.html', p_html)
            self.assertIn('case-lightbox', p_html)
            self.assertIn('aspect-ratio:', p_html)
            self.assertIn('thumb-', p_html)
            self.assertEqual(p_html.count('class="case-photo-item"'), expected_count)

    def test_video_section_integrity(self):
        root = os.path.dirname(__file__)
        with open(os.path.join(root, 'index.html'), 'r', encoding='utf-8') as f:
            index_html = f.read()
        self.assertIn('href="video.html"', index_html)
        self.assertIn('ВИДЕО', index_html)

        for req_file in ['video.html', 'video.css', 'video.js', 'assets/video/showreel-hero-loop.mp4']:
            self.assertTrue(os.path.exists(os.path.join(root, req_file)), f'{req_file} must exist')

        subpages = ['showreel', 'drone', 'developer', 'commercial', 'airport', 'tours-360']
        with open(os.path.join(root, 'video.html'), 'r', encoding='utf-8') as f:
            vh = f.read()
        for sp in subpages:
            self.assertIn(f'video/{sp}.html', vh)
            self.assertTrue(os.path.exists(os.path.join(root, 'video', f'{sp}.html')))

        with open(os.path.join(root, 'video', 'tours-360.html'), 'r', encoding='utf-8') as f:
            th = f.read()
        for tour_slug in ['3d-tour-aurus', '3dtour-mercedes-eq5', 'skoltech', 'depo']:
            self.assertIn(tour_slug, th)
        self.assertIn('Mercedes-Benz EQS', th)
        self.assertNotIn('>Mercedes-Benz EQ5<', th)

    def test_p0_security_and_reliability_gates(self):
        import importlib.util
        import pathlib
        import re

        root = pathlib.Path(os.path.dirname(__file__))

        # 1. CSS brace balance & no content-visibility on pinned #works section
        css = (root / 'style.css').read_text(encoding='utf-8')
        self.assertEqual(css.count('{'), css.count('}'), 'Unbalanced braces in style.css')
        self.assertNotIn('#works,\n#clients', css, 'content-visibility on #works breaks GSAP pin')

        # 2. Index security, calculator payload, 152-FZ, no double hero download
        idx = (root / 'index.html').read_text(encoding='utf-8')
        self.assertNotIn('specsBox.innerHTML', idx, 'XSS risk: specsBox must use safe DOM nodes')
        self.assertIn("data.source === 'configurator_2packages'", idx)
        self.assertIn('await this.postWebhook(enriched)', idx)
        self.assertIn('if (!resp.ok)', idx)
        self.assertNotRegex(idx, r'id="arhConsent"[^>]*checked')
        self.assertNotRegex(idx, r'id="formConsent"[^>]*checked')
        self.assertNotRegex(idx, r'id="heroVideo"[^>]*src=')

        # 3. 152-FZ: zero Google Fonts links across all HTML/CSS, local fonts.css present
        self.assertTrue((root / 'assets' / 'fonts' / 'fonts.css').exists())
        for ext in ('*.html', '*.css'):
            for p in root.rglob(ext):
                if '.git' in p.parts:
                    continue
                txt = p.read_text(encoding='utf-8', errors='ignore')
                self.assertNotIn('\x01', txt, f'Broken control char in {p}')
                self.assertNotIn('fonts.googleapis.com', txt, f'External Google Fonts in {p}')
                self.assertNotIn('fonts.gstatic.com', txt, f'External Google Fonts in {p}')

        # 4. MAX Cloud Function formats configurator_2packages & maps service slugs
        spec = importlib.util.spec_from_file_location(
            'max_lead_proxy', root / 'cloud_functions' / 'max_lead_proxy' / 'index.py'
        )
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        calc_msg = mod._format_lead({
            'source': 'configurator_2packages',
            'contact': '+79990001122',
            'objectType': 'Интерьер для дизайнера',
            'frames': 30,
            'package': 'Премиум пакет (Profoto)',
            'city': 'г. Анапа',
            'estimate': 'от 99 000 ₽',
        })
        self.assertIn('Премиум пакет (Profoto)', calc_msg)
        self.assertIn('от 99 000 ₽', calc_msg)
        self.assertIn('г. Анапа', calc_msg)

        contact_msg = mod._format_lead({
            'source': 'contacts_form',
            'name': 'Анна',
            'contact': '+79990001122',
            'service': 'interiors',
        })
        self.assertIn('Интерьеры', contact_msg)

        # 5. Clean GitHub Pages workflow excludes internal server files when present
        wf_path = root / '.github' / 'workflows' / 'deploy-pages.yml'
        if wf_path.exists():
            wf = wf_path.read_text(encoding='utf-8')
            self.assertNotIn('serve.py', wf)
            self.assertNotIn('leads_dashboard.html', wf)

        # 6. Yandex.Metrika 114902151 + goals, zero GA4/GTM, valid JSON-LD on key pages
        import json
        for goal in ('lead_calc_submit', 'lead_form_submit', 'click_max', 'click_tg', 'click_wa', 'click_phone'):
            self.assertIn(goal, idx)
        skip_ym = {'google8192371a9903b7b5.html', 'yandex_2e66d3fde62c041b.html', 'leads_dashboard.html'}
        for p in root.rglob('*.html'):
            if '.git' in p.parts or p.name in skip_ym:
                continue
            txt = p.read_text(encoding='utf-8', errors='ignore')
            self.assertIn('114902151', txt, f'Missing Yandex.Metrika on {p}')
            self.assertNotIn('googletagmanager.com', txt, f'152-FZ violation GTM on {p}')
            self.assertNotIn('google-analytics.com', txt, f'152-FZ violation GA on {p}')

        jsonld_pages = [
            root / 'index.html',
            root / 'projects.html',
            root / 'video.html',
            *sorted((root / 'projects').glob('*.html')),
            *sorted((root / 'video').glob('*.html')),
        ]
        for p in jsonld_pages:
            txt = p.read_text(encoding='utf-8')
            blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', txt, re.S)
            self.assertTrue(blocks, f'Missing JSON-LD on {p}')
            for b in blocks:
                json.loads(b)
            self.assertIn('https://bypetrov.com', txt, f'Missing developer backlink on {p}')

        # 7. GEO / AI-SEO readiness (llms.txt, llms-full.txt, AI bots in robots.txt, FAQPage)
        self.assertTrue((root / 'llms.txt').exists(), 'llms.txt must exist')
        self.assertTrue((root / 'llms-full.txt').exists(), 'llms-full.txt must exist')
        robots_txt = (root / 'robots.txt').read_text(encoding='utf-8')
        for bot in ('OAI-SearchBot', 'GPTBot', 'PerplexityBot', 'ClaudeBot'):
            self.assertIn(bot, robots_txt)
        self.assertIn('"@type": "FAQPage"', idx)
        self.assertIn('llms.txt', idx)

        # 8. Anti-spam & Yandex SmartCaptcha client + server checks
        self.assertIn('smartcaptcha.yandexcloud.net/captcha.js', idx)
        self.assertIn('arhHoneypot', idx)
        self.assertIn('getSmartCaptchaToken', idx)
        # Honeypot & instant bot timing trap in Cloud Function handler
        hp_res = mod.handler(
            {
                'httpMethod': 'POST',
                'headers': {'Origin': 'https://focus-photocompany.ru'},
                'body': json.dumps({
                    'contact': '+79990001122',
                    '_hp_company_sec': 'bot-filled',
                }),
            },
            None,
        )
        os.environ.setdefault('MAX_BOT_TOKEN', 'dummy')
        os.environ.setdefault('MAX_CHAT_IDS', '123')
        hp_res = mod.handler(
            {
                'httpMethod': 'POST',
                'headers': {'Origin': 'https://focus-photocompany.ru'},
                'body': json.dumps({
                    'contact': '+79990001122',
                    '_hp_company_sec': 'bot-filled',
                }),
            },
            None,
        )
        self.assertEqual(hp_res['statusCode'], 200)
        self.assertTrue(json.loads(hp_res['body']).get('filtered'))

        fast_res = mod.handler(
            {
                'httpMethod': 'POST',
                'headers': {'Origin': 'https://focus-photocompany.ru'},
                'body': json.dumps({
                    'contact': '+79990001122',
                    '_form_elapsed_ms': 350,
                }),
            },
            None,
        )
        self.assertEqual(fast_res['statusCode'], 200)
        self.assertTrue(json.loads(fast_res['body']).get('filtered'))

        # 9. Regression: exact spam template from MAX chat must be silently filtered
        spam_res = mod.handler(
            {
                'httpMethod': 'POST',
                'headers': {'Origin': 'https://focus-photocompany.ru'},
                'body': json.dumps({
                    'name': 'Дарина',
                    'contact': '+79161271873',
                    'service': 'interiors',
                    'message': 'Здравствуйте, если не отвечаю на звонок напишите в макс или ватсап +79161271873',
                    '_form_elapsed_ms': 12000,
                }),
            },
            None,
        )
        self.assertEqual(spam_res['statusCode'], 200)
        self.assertTrue(json.loads(spam_res['body']).get('filtered'))

        # Real client lead must pass spam classifier cleanly
        self.assertEqual(
            mod._classify_spam('+79181234567', 'Нужна интерьерная съёмка 25 номеров в Анапе'),
            'ok',
        )
        self.assertEqual(
            mod._classify_spam('+79181234567', 'Если не отвечаю, напишите в ватсап'),
            'warn',
        )
        self.assertIn('isKnownSpamTemplate', idx)

if __name__ == '__main__':
    unittest.main()
