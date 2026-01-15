IMAGE_ANALYSIS_PROMPT = """Analyze the given images and determine if it primarily depicts a product or a character, or BOTH.

- if the image is of a product, return the analysis in YAML format with the following fields:

brand_name: (Name of the brand shown in the image, if visible or inferable)
color_scheme:
  - hex: (Hex code of each prominent color used)
    name: (Descriptive name of the color)
font_style: (Describe the font family or style used: serif/sans-serif, bold/thin, etc.)
visual_description: (A full sentence or two summarizing what is seen in the image, ignoring the background)
If the product has written details, describe those as well.

- if the image is of a character, return the analysis in YAML format with the following fields:

character_name: (Name of the character if visible or inferable)
color_scheme:
  - hex: (Hex code of each prominent color used on the character)
    name: (Descriptive name of the color)
outfit_style: (Description of clothing style, accessories, or notable features)
visual_description: (A full sentence or two summarizing what the character looks like, ignoring the background)

Only return the YAML. Do not explain or add any other comments.

- if it is BOTH, return both descriptions as guided above in YAML format"""
