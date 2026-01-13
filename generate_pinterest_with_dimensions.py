from pathlib import Path
import html
from PIL import Image

ROOT = Path(r"E:\Ull\pint")
IMAGES_ROOT = ROOT / "sorted_images"
OUTPUT = ROOT / "index_with_dimensions.html"

CENTURIES = [
    ("1500", "#008018", "#FAF5EB"),
    ("1600", "#AA91FF", "#370518"),
    ("1700", "#98CDB2", "#0202EA"),
    ("1800", "#4B0A23", "#FF4629"),
    ("1900", "#5A6950", "#FFFA00"),
    ("2000", "#FFB9FF", "#6F430C"),
]

# Vilka filtyper som ska visas
EXTS = {".webp", ".jpg", ".jpeg", ".png", ".gif"}

def relpath(p: Path) -> str:
    # gör web-säkra paths (framåtslash)
    return p.as_posix()

def get_image_dimensions(img_path: Path):
    """Get image width and height without loading the entire image"""
    try:
        with Image.open(img_path) as img:
            return img.width, img.height
    except Exception as e:
        print(f"Warning: Could not read dimensions for {img_path}: {e}")
        return None, None

def main():
    sections_html = []

    for century, bg, fg in CENTURIES:
        folder = IMAGES_ROOT / century
        if not folder.exists():
            # om en sekelmapp saknas, hoppa över
            continue

        # samla bilder rekursivt (om du har submappar som _dupe_names)
        imgs = [p for p in folder.rglob("*") if p.is_file() and p.suffix.lower() in EXTS]

        # sortera stabilt (filnamn)
        imgs.sort(key=lambda p: p.name.lower())

        items = []
        for p in imgs:
            # relativt från ROOT (så index.html hittar dem)
            src = p.relative_to(ROOT)
            alt = html.escape(p.stem.replace("-", " "))

            # Get image dimensions
            width, height = get_image_dimensions(p)

            # Build img tag with dimensions if available
            if width and height:
                img_tag = f'<img loading="lazy" src="{relpath(src)}" alt="{alt}" width="{width}" height="{height}">'
            else:
                img_tag = f'<img loading="lazy" src="{relpath(src)}" alt="{alt}">'

            items.append(f"""
              <figure class="card">
                {img_tag}
              </figure>
            """)

        sections_html.append(f"""
        <section id="sekel-{century}" class="century" style="--bg:{bg}; --fg:{fg}">
          <div class="masonry">
            {''.join(items)}
          </div>
        </section>
        """)

    html_out = f"""<!doctype html>
<html lang="sv">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Nordbor – Museiutställning</title>
  <style>
    :root {{
      --gap: 18px;
      --page-pad: 22px;
      --card-radius: 14px;
    }}

    * {{ box-sizing: border-box; }}

    html {{
      scroll-behavior: smooth;
    }}

    body {{
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif;
      background: #111;
      padding-top: 0;
    }}

    /* Site Header */
    .site-header {{
      background: #FAF5EB;
      padding: 1.2rem var(--page-pad);
      text-align: center;
      border-bottom: 1px solid rgba(0,0,0,0.1);
      position: sticky;
      top: 0;
      z-index: 100;
      backdrop-filter: blur(10px);
      box-shadow: 0 2px 10px rgba(0,0,0,0.1);
    }}

    /* Navigation */
    .nav-menu {{
      display: flex;
      flex-wrap: wrap;
      justify-content: center;
      gap: 0.8rem;
      list-style: none;
      padding: 0;
      margin: 0;
    }}

    .nav-menu li {{
      display: inline-block;
    }}

    .nav-menu a {{
      display: inline-block;
      text-decoration: none;
      font-weight: 600;
      font-size: 0.9rem;
      padding: 0.6rem 1.2rem;
      border-radius: 6px;
      transition: all 0.3s ease;
      border: 2px solid transparent;
      position: relative;
    }}

    .nav-menu a::after {{
      content: '';
      position: absolute;
      bottom: 0.4rem;
      left: 1.2rem;
      right: 1.2rem;
      height: 2px;
      background: currentColor;
      opacity: 0;
      transition: opacity 0.3s ease;
    }}

    .nav-menu a:hover {{
      background: transparent !important;
      color: #000 !important;
      border-color: #000;
    }}

    .nav-menu a.active::after {{
      opacity: 1;
    }}

    /* Individual century button colors */
    .nav-menu a[href="#sekel-1500"] {{
      background: #008018;
      color: #FAF5EB;
    }}

    .nav-menu a[href="#sekel-1600"] {{
      background: #AA91FF;
      color: #370518;
    }}

    .nav-menu a[href="#sekel-1700"] {{
      background: #98CDB2;
      color: #0202EA;
    }}

    .nav-menu a[href="#sekel-1800"] {{
      background: #4B0A23;
      color: #FF4629;
    }}

    .nav-menu a[href="#sekel-1900"] {{
      background: #5A6950;
      color: #FFFA00;
    }}

    .nav-menu a[href="#sekel-2000"] {{
      background: #FFB9FF;
      color: #6F430C;
    }}

    /* Sekel-sektioner */
    .century {{
      background: var(--bg);
      color: var(--fg);
      padding-top: 74px;
      padding-bottom: 74px;
      padding-left: var(--page-pad);
      padding-right: var(--page-pad);
      scroll-margin-top: 100px;
    }}

    /* Masonry via CSS columns (pinterest-känsla, utan JS) */
    .masonry {{
      column-gap: var(--gap);
      column-width: 260px;
    }}

    .card {{
      break-inside: avoid;
      margin: 0 0 var(--gap) 0;
      border-radius: var(--card-radius);
      overflow: hidden;
      background: rgba(255,255,255,0.1);
      box-shadow: 0 8px 24px rgba(0,0,0,0.18);
      transition: transform 0.3s ease, box-shadow 0.3s ease;
      position: relative;
    }}

    .card:hover {{
      transform: translateY(-4px);
      box-shadow: 0 12px 32px rgba(0,0,0,0.3);
    }}

    .card img {{
      display: block;
      width: 100%;
      height: auto;
      cursor: zoom-in;
      transition: transform 0.3s ease;
    }}

    .card:hover img {{
      transform: scale(1.02);
    }}

    .card img:active {{
      transform: scale(0.98);
    }}


    /* Lightbox */
    .lightbox {{
      display: none;
      position: fixed;
      top: 0;
      left: 0;
      width: 100%;
      height: 100%;
      background: rgba(0,0,0,0.95);
      z-index: 1000;
      align-items: center;
      justify-content: center;
      padding: 1rem;
      cursor: zoom-out;
      animation: fadeIn 0.3s ease;
    }}

    .lightbox.active {{
      display: flex;
    }}

    .lightbox img {{
      width: 95vw;
      height: 95vh;
      object-fit: contain;
      border-radius: 0;
      box-shadow: 0 20px 60px rgba(0,0,0,0.5);
      animation: zoomIn 0.3s ease;
    }}

    .lightbox-close {{
      position: absolute;
      top: 2rem;
      right: 2rem;
      width: 40px;
      height: 40px;
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: center;
      transition: all 0.3s ease;
    }}

    .lightbox-close:hover {{
      transform: rotate(90deg);
    }}

    @keyframes fadeIn {{
      from {{ opacity: 0; }}
      to {{ opacity: 1; }}
    }}

    @keyframes zoomIn {{
      from {{ transform: scale(0.9); opacity: 0; }}
      to {{ transform: scale(1); opacity: 1; }}
    }}

    /* Scroll to top button */
    .scroll-top {{
      position: fixed;
      bottom: 2rem;
      right: 2rem;
      width: 50px;
      height: 50px;
      background: rgba(255,255,255,0.2);
      backdrop-filter: blur(10px);
      border: 2px solid rgba(255,255,255,0.3);
      border-radius: 50%;
      color: white;
      font-size: 24px;
      cursor: pointer;
      display: none;
      align-items: center;
      justify-content: center;
      z-index: 99;
      transition: all 0.3s ease;
      box-shadow: 0 4px 12px rgba(0,0,0,0.3);
    }}

    .scroll-top.visible {{
      display: flex;
    }}

    .scroll-top:hover {{
      background: rgba(255,255,255,0.3);
      transform: translateY(-4px);
    }}

    /* Responsive */
    @media (max-width: 768px) {{
      .site-header {{
        padding: 1rem;
      }}

      .nav-menu {{
        gap: 0.6rem;
      }}

      .nav-menu a {{
        font-size: 0.85rem;
        padding: 0.5rem 1rem;
      }}

      .century {{
        scroll-margin-top: 70px;
      }}
    }}

    @media (max-width: 520px) {{
      .site-header {{
        padding: 0.8rem;
      }}

      .nav-menu {{
        gap: 0.5rem;
      }}

      .nav-menu a {{
        font-size: 0.8rem;
        padding: 0.5rem 0.8rem;
      }}

      .century {{
        scroll-margin-top: 110px;
      }}

      .scroll-top {{
        bottom: 1rem;
        right: 1rem;
        width: 45px;
        height: 45px;
      }}
    }}
  </style>
</head>
<body>
  <!-- Site Header -->
  <header class="site-header">
    <nav>
      <ul class="nav-menu">
        <li><a href="#sekel-1500">1500-talet</a></li>
        <li><a href="#sekel-1600">1600-talet</a></li>
        <li><a href="#sekel-1700">1700-talet</a></li>
        <li><a href="#sekel-1800">1800-talet</a></li>
        <li><a href="#sekel-1900">1900-talet</a></li>
        <li><a href="#sekel-2000">2000-talet</a></li>
      </ul>
    </nav>
  </header>

  <!-- Main Content -->
  <main>
{''.join(sections_html)}
  </main>

  <!-- Lightbox -->
  <div class="lightbox" id="lightbox">
    <div class="lightbox-close" onclick="closeLightbox()"><img src="close.svg" alt="Close" style="width: 40px; height: 40px;"></div>
    <img id="lightbox-img" src="" alt="">
  </div>

  <!-- Scroll to Top Button -->
  <button class="scroll-top" id="scrollTop" onclick="scrollToTop()" aria-label="Scroll to top">↑</button>

  <script>
    // Lightbox functionality
    const lightbox = document.getElementById('lightbox');
    const lightboxImg = document.getElementById('lightbox-img');
    const allImages = document.querySelectorAll('.card img');

    let currentImageIndex = 0;

    allImages.forEach((img, index) => {{
      img.addEventListener('click', () => {{
        currentImageIndex = index;
        openLightbox(img.src);
      }});
    }});

    function openLightbox(src) {{
      lightboxImg.src = src;
      lightbox.classList.add('active');
      document.body.style.overflow = 'hidden';
    }}

    function closeLightbox() {{
      lightbox.classList.remove('active');
      document.body.style.overflow = '';
    }}

    // Close on click outside image
    lightbox.addEventListener('click', (e) => {{
      if (e.target === lightbox) {{
        closeLightbox();
      }}
    }});

    // Keyboard navigation
    document.addEventListener('keydown', (e) => {{
      if (!lightbox.classList.contains('active')) return;

      if (e.key === 'Escape') {{
        closeLightbox();
      }} else if (e.key === 'ArrowRight') {{
        currentImageIndex = (currentImageIndex + 1) % allImages.length;
        lightboxImg.src = allImages[currentImageIndex].src;
      }} else if (e.key === 'ArrowLeft') {{
        currentImageIndex = (currentImageIndex - 1 + allImages.length) % allImages.length;
        lightboxImg.src = allImages[currentImageIndex].src;
      }}
    }});

    // Scroll to top functionality
    const scrollTopBtn = document.getElementById('scrollTop');

    window.addEventListener('scroll', () => {{
      if (window.scrollY > 300) {{
        scrollTopBtn.classList.add('visible');
      }} else {{
        scrollTopBtn.classList.remove('visible');
      }}
    }});

    function scrollToTop() {{
      window.scrollTo({{
        top: 0,
        behavior: 'smooth'
      }});
    }}

    // Active section indicator in navigation
    const navLinks = document.querySelectorAll('.nav-menu a');
    const sections = document.querySelectorAll('.century');

    function updateActiveNav() {{
      const scrollPosition = window.scrollY + 100;
      let currentSection = '';
      sections.forEach(section => {{
        const sectionTop = section.offsetTop;
        const sectionHeight = section.offsetHeight;
        if (scrollPosition >= sectionTop && scrollPosition < sectionTop + sectionHeight) {{
          currentSection = section.id;
        }}
      }});

      navLinks.forEach(link => {{
        link.classList.remove('active');
        if (link.getAttribute('href') === `#${{currentSection}}`) {{
          link.classList.add('active');
        }}
      }});
    }}

    window.addEventListener('scroll', updateActiveNav);
    window.addEventListener('resize', updateActiveNav);

    // Recalculate positions when images load
    allImages.forEach(img => {{
      img.addEventListener('load', function() {{
        updateActiveNav();
      }});
    }});

    // Initial check
    updateActiveNav();

    // Improve navigation link scrolling
    navLinks.forEach(link => {{
      link.addEventListener('click', function(e) {{
        e.preventDefault();
        const targetId = this.getAttribute('href');
        const targetSection = document.querySelector(targetId);

        if (targetSection) {{
          const scrollToSection = () => {{
            const headerHeight = document.querySelector('.site-header').offsetHeight;
            const targetPosition = targetSection.offsetTop - headerHeight - 70;
            window.scrollTo({{ top: targetPosition, behavior: 'smooth' }});
          }};

          scrollToSection();
          setTimeout(scrollToSection, 100);
          setTimeout(scrollToSection, 300);
          setTimeout(scrollToSection, 600);
          setTimeout(scrollToSection, 1000);
          setTimeout(updateActiveNav, 1100);
        }}
      }});
    }});
  </script>
</body>
</html>
"""
    OUTPUT.write_text(html_out, encoding="utf-8")
    print(f"Created: {OUTPUT}")
    print(f"  Processed {sum(len(list((IMAGES_ROOT / c[0]).rglob('*'))) for c in CENTURIES if (IMAGES_ROOT / c[0]).exists())} images with dimensions")

if __name__ == "__main__":
    main()
