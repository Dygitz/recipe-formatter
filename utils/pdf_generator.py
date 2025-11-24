from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, ListFlowable, ListItem, Table, TableStyle, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.pdfbase.pdfmetrics import stringWidth

def generate_recipe_pdf(recipe_data, image_path, output_path):
    """
    Generates a formatted PDF with the recipe and image.
    """
    doc = SimpleDocTemplate(output_path, pagesize=letter,
                            rightMargin=50, leftMargin=50,
                            topMargin=50, bottomMargin=50)
    
    Story = []
    styles = getSampleStyleSheet()
    
    # Update styles to use Helvetica (closest standard PDF font to Avenir)
    # Update styles to use Helvetica (closest standard PDF font to Avenir)
    for style_name in styles.byName:
        style = styles[style_name]
        style.fontName = 'Helvetica'
        if 'Heading' in style_name:
            style.fontName = 'Helvetica-Bold'
            
    # Custom adjustments
    styles["Heading3"].fontSize = 14
    styles["Heading3"].leading = 18
    
    # Localization
    lang = getattr(recipe_data, 'language', 'en')
    headers = {
        'en': {'title': 'Recipe', 'time': 'Total Time', 'servings': 'Servings', 'ing': 'INGREDIENTS', 'inst': 'INSTRUCTIONS'},
        'de': {'title': 'Rezept', 'time': 'Gesamtzeit', 'servings': 'Portionen', 'ing': 'ZUTATEN', 'inst': 'ZUBEREITUNG'}
    }
    text = headers.get(lang, headers['en'])

    # --- Header Section (Title/Meta/Ingredients Left, Image Right) ---
    
    # Left Column: Title, Meta, and Ingredients
    title_style = styles["Heading1"]
    title_style.alignment = 0 # Left
    title_style.fontSize = 24
    title_style.leading = 28
    
    meta_style = styles["Normal"]
    meta_style.alignment = 0 # Left
    meta_style.fontSize = 12
    
    header_left_elements = []
    
    # Use extracted title, or fallback to localized default if empty/generic
    display_title = recipe_data.title if recipe_data.title and recipe_data.title != "Recipe" else text['title']
    header_left_elements.append(Paragraph(display_title, title_style))
    header_left_elements.append(Spacer(1, 10))
    
    if recipe_data.total_time:
        header_left_elements.append(Paragraph(f"<b>{text['time']}:</b> {recipe_data.total_time}", meta_style))
    if recipe_data.servings:
        header_left_elements.append(Paragraph(f"<b>{text['servings']}:</b> {recipe_data.servings}", meta_style))
    
    header_left_elements.append(Spacer(1, 12))
    header_left_elements.append(HRFlowable(width="100%", thickness=1, color=colors.black))
    header_left_elements.append(Spacer(1, 12))
    
    # Ingredients (moved to left column)
    header_left_elements.append(Paragraph(text['ing'], styles["Heading3"]))
    header_left_elements.append(Spacer(1, 6))
    
    # --- Build aligned ingredient bullets (qty + ingredient from Pydantic model) ---
    
    normal_style = styles["Normal"]
    font_name = normal_style.fontName
    font_size = normal_style.fontSize
    
    # Find the widest quantity
    max_qty_width = 0.0
    for ing in recipe_data.ingredients:
        if ing.quantity:
            w = stringWidth(ing.quantity, font_name, font_size)
            if w > max_qty_width:
                max_qty_width = w
    
    space_width = stringWidth(" ", font_name, font_size)
    ingredient_items = []
    
    # Build padded text so ingredient starts 2 spaces after longest quantity
    for ing in recipe_data.ingredients:
        if ing.quantity:
            current_width = stringWidth(ing.quantity, font_name, font_size)
            diff = max_qty_width - current_width
            extra_spaces = int(round(diff / space_width)) + 2
            padding = "&nbsp;" * extra_spaces
            line_text = f"{ing.quantity}{padding}{ing.item}"
        else:
            # No quantity -> indent to where ingredient column starts
            base_spaces = int(round(max_qty_width / space_width)) + 2
            padding = "&nbsp;" * base_spaces
            line_text = f"{padding}{ing.item}"
        
        ingredient_items.append(ListItem(Paragraph(line_text, normal_style)))
    
    header_left_elements.append(
        ListFlowable(
            ingredient_items,
            bulletType='bullet',
            start='circle',
            leftIndent=20
        )
    )
        
    # Right Column: Image
    try:
        img = Image(image_path)
        # Max width for image is roughly 2.5 inches
        max_img_width = 2.5 * inch
        aspect = img.imageHeight / float(img.imageWidth)
        img.drawWidth = max_img_width
        img.drawHeight = max_img_width * aspect
        
        # Align image to top right (effectively done by table structure)
    except Exception as e:
        print(f"Error adding image: {e}")
        img = Paragraph("[Image Error]", styles["Normal"])

    # Table for Header
    # Col widths: Left takes more space now
    header_data = [[header_left_elements, img]]
    header_table = Table(header_data, colWidths=[4.5*inch, 2.5*inch])
    header_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (0,-1), 20), # Add 20 padding to right of first column
        ('RIGHTPADDING', (1,0), (1,-1), 0),  # No padding for image column
    ]))
    
    Story.append(header_table)
    Story.append(Spacer(1, 20))
    
    # --- Instructions Section ---
    Story.append(Paragraph(text['inst'], styles["Heading3"]))
    Story.append(Spacer(1, 10))
    
    # Use a Table for instructions to ensure perfect alignment
    inst_data = []
    for i, inst in enumerate(recipe_data.instructions, 1):
        # Column 1: Number with period
        # Column 2: Instruction text
        inst_data.append([
            Paragraph(f"{i}.", styles["Normal"]),
            Paragraph(inst, styles["Normal"])
        ])
    
    # Available width = Page width (612) - Margins (100) = 512
    inst_table = Table(inst_data, colWidths=[30, 482])
    inst_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (-1,-1), 0),
        ('BOTTOMPADDING', (0,0), (-1,-1), 12), # Space between steps
    ]))
    
    Story.append(inst_table)
    
    doc.build(Story)
