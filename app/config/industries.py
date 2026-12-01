"""Deterministic industry configurations for SoCo Agent.

Users should not have to choose their tone or voice. These profiles are
predefined and deterministically assigned based on the business's industry.
Observances are comprehensively mapped from the industry reference dataset
across all 12 calendar months for all 9 supported industries.
"""

from __future__ import annotations

from app.models.industry import IndustryObservance, IndustryProfile, IndustryType


INDUSTRY_PROFILES: dict[IndustryType, IndustryProfile] = {
    # =========================================================================
    # 1. CONSTRUCTION & CIVIL ENGINEERING
    # =========================================================================
    IndustryType.CONSTRUCTION_CIVIL_ENGINEERING: IndustryProfile(
        id=IndustryType.CONSTRUCTION_CIVIL_ENGINEERING,
        display_name="Construction / Civil Engineering",
        tone="Professional, confident, and informative",
        voice="Technical, authoritative, and accessible",
        focus_areas=[
            "Infrastructure projects and municipal improvements",
            "Civil and structural engineering developments",
            "Building regulations, codes, and zoning compliance",
            "Job site safety standards and fall protection (OSHA)",
            "Sustainable building materials, LEED, and resilient roofing",
        ],
        recommended_hashtags=[
            "#CivilEngineering",
            "#Infrastructure",
            "#ConstructionSafety",
            "#BuildingBetter",
            "#EngineeringExcellence",
            "#SafetyFirst",
            "#BuiltEnvironment",
        ],
        observances=[
            # January
            IndustryObservance(name="International Public Domain Day", month=1, day=1, description="Blueprints and structural design heritage", keywords=["blueprints", "design", "architecture", "heritage"], priority=2),
            IndustryObservance(name="World Braille Day", month=1, day=4, description="Accessible buildings and universal design", keywords=["accessibility", "universal design", "ada", "building"], priority=2),
            IndustryObservance(name="National Clean Off Your Desk Day", month=1, day=12, floating_rule="2nd_mon_jan", description="Job site safety and clean work sites", keywords=["safety", "clean", "jobsite", "organized"], priority=1),
            # February
            IndustryObservance(name="World Pulses Day", month=2, day=10, description="Sustainable facilities and agri-construction", keywords=["sustainable", "agriculture", "facilities"], priority=2),
            IndustryObservance(name="International Day of Women & Girls in Science", month=2, day=11, description="Women in construction and engineering", keywords=["women", "stem", "engineering", "careers"], priority=1),
            IndustryObservance(name="National Engineers Week", month=2, day=15, floating_rule="3rd_week_feb", description="Honoring civil and structural engineers", keywords=["engineers", "civil engineering", "structural", "infrastructure"], priority=1),
            # March
            IndustryObservance(name="World Wildlife Day", month=3, day=3, description="Eco-friendly building and biodiversity green roofs", keywords=["eco", "green roof", "wildlife", "environmental"], priority=2),
            IndustryObservance(name="World Water Day", month=3, day=22, description="Stormwater systems and civil drainage infrastructure", keywords=["water", "stormwater", "drainage", "civil"], priority=1),
            IndustryObservance(name="World Meteorological Day", month=3, day=23, description="Roofing, weatherproofing, and building envelopes", keywords=["weatherproofing", "roofing", "envelope", "resilience"], priority=1),
            # April
            IndustryObservance(name="National DIY Day", month=4, day=2, description="Professional craftsmanship vs DIY roofing", keywords=["diy", "craftsmanship", "professional", "roofing"], priority=2),
            IndustryObservance(name="Earth Day", month=4, day=22, description="Solar roofs, green building, and sustainable materials", keywords=["earth", "solar", "sustainability", "green building"], priority=1),
            IndustryObservance(name="Workers' Memorial Day / Safety & Health at Work", month=4, day=28, description="Job site safety and fall protection protocols", keywords=["safety", "fall protection", "osha", "workers"], priority=1),
            # May
            IndustryObservance(name="National Skilled Trades Day", month=5, day=6, floating_rule="1st_wed_may", description="Celebrating roofers, masons, and skilled trades", keywords=["trades", "roofers", "craftsmanship", "skills"], priority=1),
            IndustryObservance(name="International Day of Light", month=5, day=16, description="Skylights, daylighting, and energy efficiency", keywords=["daylighting", "energy", "skylights", "lighting"], priority=2),
            IndustryObservance(name="World Bee Day", month=5, day=20, description="Pollinator-friendly green roofs and urban eco-roofs", keywords=["green roof", "pollinator", "eco", "environment"], priority=2),
            # June
            IndustryObservance(name="World Environment Day", month=6, day=5, description="Green building standards and LEED certifications", keywords=["leed", "green building", "environment", "standards"], priority=1),
            IndustryObservance(name="World Day to Combat Desertification & Drought", month=6, day=17, description="Erosion control, stormwater BMPs, and soil stability", keywords=["erosion", "stormwater", "soil", "grading"], priority=2),
            IndustryObservance(name="International Women in Engineering Day", month=6, day=23, description="Spotlighting women leading civil engineering projects", keywords=["women", "engineering", "stem", "leaders"], priority=1),
            # July
            IndustryObservance(name="National Wildland Firefighter Day", month=7, day=2, description="Fire-resistant roofing and building materials", keywords=["fire", "roofing", "materials", "safety"], priority=2),
            IndustryObservance(name="World Population Day", month=7, day=11, description="Urbanization and growing infrastructure needs", keywords=["urbanization", "housing", "infrastructure", "growth"], priority=2),
            IndustryObservance(name="National Rain Day", month=7, day=29, description="Roof drainage, waterproofing, and leak prevention", keywords=["drainage", "waterproofing", "roof", "maintenance"], priority=1),
            # August
            IndustryObservance(name="International Youth Day", month=8, day=12, description="Construction apprenticeships and next-gen builders", keywords=["apprenticeship", "youth", "trades", "training"], priority=1),
            IndustryObservance(name="National Thrift Shop Day", month=8, day=17, description="Recycling and reuse of architectural building materials", keywords=["reuse", "salvage", "recycling", "materials"], priority=2),
            IndustryObservance(name="National Aviation Day", month=8, day=19, description="Drone surveying and tech-enabled roof inspections", keywords=["drone", "inspection", "technology", "surveying"], priority=1),
            # September
            IndustryObservance(name="National Skyscraper Day", month=9, day=3, description="High-rise construction and urban civil engineering", keywords=["skyscraper", "high-rise", "structural", "urban"], priority=1),
            IndustryObservance(name="International Coastal Cleanup Day", month=9, day=19, floating_rule="3rd_sat_sep", description="Shoreline infrastructure and coastal erosion control", keywords=["coastal", "erosion", "infrastructure", "marine"], priority=2),
            IndustryObservance(name="Falls Prevention Awareness Day", month=9, day=22, description="Roofing and elevated job site fall prevention (OSHA)", keywords=["fall prevention", "roofing", "safety", "osha"], priority=1),
            # October
            IndustryObservance(name="World Habitat Day", month=10, day=5, floating_rule="1st_mon_oct", description="Safe, resilient, and affordable housing access", keywords=["housing", "shelter", "community", "residential"], priority=1),
            IndustryObservance(name="World Architecture Day", month=10, day=5, floating_rule="1st_mon_oct", description="Design meets build in the modern built environment", keywords=["architecture", "design", "built environment", "commercial"], priority=1),
            IndustryObservance(name="International Day for Disaster Risk Reduction", month=10, day=13, description="Resilient construction and storm-tested structural systems", keywords=["disaster", "resilience", "storm", "hurricane"], priority=2),
            IndustryObservance(name="World Standards Day", month=10, day=14, description="Building codes, material safety, and engineering standards", keywords=["standards", "codes", "compliance", "quality"], priority=1),
            # November
            IndustryObservance(name="World Urbanism Day", month=11, day=8, description="City planning, zoning, and municipal smart infrastructure", keywords=["urban planning", "smart cities", "infrastructure", "zoning"], priority=1),
            IndustryObservance(name="America Recycles Day", month=11, day=15, description="Recycling construction waste and shingle materials", keywords=["recycling", "waste", "sustainability", "roofing"], priority=2),
            IndustryObservance(name="National Entrepreneurs Day", month=11, day=17, floating_rule="3rd_tue_nov", description="Spotlighting construction and roofing business founders", keywords=["entrepreneurs", "contractors", "business", "startups"], priority=1),
            IndustryObservance(name="World Toilet Day", month=11, day=19, description="Sanitation infrastructure and municipal water works", keywords=["sanitation", "water", "plumbing", "civil"], priority=2),
            # December
            IndustryObservance(name="World Soil Day", month=12, day=5, description="Geotechnical engineering, site prep, and foundation soil health", keywords=["geotechnical", "soil", "foundation", "site prep"], priority=1),
            IndustryObservance(name="National Miners Day", month=12, day=6, description="Raw materials, aggregates, and construction supply chain", keywords=["aggregates", "materials", "mining", "supply chain"], priority=2),
            IndustryObservance(name="International Mountain Day", month=12, day=11, description="Steep slope roofing safety and hillside engineering", keywords=["steep slope", "roofing", "slope", "hillside"], priority=2),
        ],
        writing_guidelines=[
            "Highlight safety protocols, durability, engineering rigor, and structural integrity.",
            "Explain technical concepts clearly so clients and stakeholders understand project value.",
            "Celebrate team craftsmanship, milestones, and community impact.",
        ],
    ),

    # =========================================================================
    # 2. NONPROFIT & PHILANTHROPY
    # =========================================================================
    IndustryType.NONPROFIT: IndustryProfile(
        id=IndustryType.NONPROFIT,
        display_name="Nonprofit & Philanthropy",
        tone="Compassionate, encouraging, and community-focused",
        voice="Empathetic, informative, and action-oriented",
        focus_areas=[
            "Community needs, housing insecurity, and shelter relief",
            "Transparent stewardship, financial integrity, and donor trust",
            "Volunteer appreciation, board service, and community mobilization",
            "Grassroots impact stories, dignity in care, and family support",
            "Strategic giving campaigns, seasonal food drives, and Giving Tuesday",
        ],
        recommended_hashtags=[
            "#NonprofitWork",
            "#Nonprofit",
            "#CommunityImpact",
            "#GivingTuesday",
            "#VolunteerMatters",
            "#MakeADifference",
            "#MissionDriven",
            "#SocialGood",
        ],
        observances=[
            # January
            IndustryObservance(name="National Human Trafficking Awareness Day", month=1, day=11, description="Raising community awareness and victim support", keywords=["awareness", "support", "community", "justice"], priority=1),
            IndustryObservance(name="Martin Luther King Jr. Day", month=1, day=19, floating_rule="3rd_mon_jan", description="National day of community service and civil rights legacy", keywords=["service", "mlk", "civil rights", "equality"], priority=1),
            IndustryObservance(name="National Blood Donor Month", month=1, day=15, is_month_long=True, description="Encouraging lifesaving blood donations for local clinics", keywords=["blood drive", "lifesaver", "health", "donation"], priority=2),
            # February
            IndustryObservance(name="World Cancer Day", month=2, day=4, description="Mobilizing healthcare support and patient advocacy", keywords=["cancer", "healthcare", "advocacy", "hope"], priority=1),
            IndustryObservance(name="Random Acts of Kindness Day", month=2, day=17, description="Celebrating compassion, small kindnesses, and donor care", keywords=["kindness", "compassion", "community", "giving"], priority=1),
            IndustryObservance(name="World Day of Social Justice", month=2, day=20, description="Upholding equal opportunity and human dignity", keywords=["social justice", "equity", "dignity", "advocacy"], priority=2),
            # March
            IndustryObservance(name="International Women’s Day", month=3, day=8, description="Spotlighting women leaders and global empowerment programs", keywords=["women", "empowerment", "leadership", "community"], priority=1),
            IndustryObservance(name="International Day of Happiness", month=3, day=20, description="Spreading joy and fostering community connection", keywords=["joy", "community", "wellbeing", "connection"], priority=2),
            IndustryObservance(name="World Water Day", month=3, day=22, description="Clean drinking water access and global WASH initiatives", keywords=["clean water", "sustainability", "global health", "relief"], priority=1),
            # April
            IndustryObservance(name="World Health Day", month=4, day=7, description="Universal health access and preventative care clinics", keywords=["health", "equity", "wellness", "care"], priority=1),
            IndustryObservance(name="Earth Day", month=4, day=22, description="Environmental conservation, tree planting, and climate stewardship", keywords=["earth", "conservation", "climate", "environment"], priority=1),
            IndustryObservance(name="National Volunteer Week", month=4, day=21, floating_rule="3rd_week_oct", description="Honoring the dedicated volunteers driving our mission forward", keywords=["volunteer", "gratitude", "service", "community"], priority=1),
            # May
            IndustryObservance(name="Mental Health Awareness Month", month=5, day=15, is_month_long=True, description="Ending stigma and supporting mental health counseling", keywords=["mental health", "wellness", "counseling", "support"], priority=1),
            IndustryObservance(name="World Red Cross and Red Crescent Day", month=5, day=8, description="Honoring emergency humanitarian workers and crisis volunteers", keywords=["humanitarian", "relief", "crisis", "volunteers"], priority=2),
            IndustryObservance(name="World Hunger Day", month=5, day=28, description="Sustainable solutions to chronic hunger and food insecurity", keywords=["hunger", "food access", "nutrition", "relief"], priority=1),
            # June
            IndustryObservance(name="World Environment Day", month=6, day=5, description="Grassroots climate action and ecosystem restoration", keywords=["environment", "climate", "conservation", "green"], priority=1),
            IndustryObservance(name="World Refugee Day", month=6, day=20, description="Supporting displaced families with shelter and legal aid", keywords=["refugee", "shelter", "humanitarian", "hope"], priority=2),
            IndustryObservance(name="Juneteenth National Independence Day", month=6, day=19, description="Freedom, community reflection, and racial equity initiatives", keywords=["freedom", "equity", "community", "justice"], priority=1),
            # July
            IndustryObservance(name="Nelson Mandela International Day", month=7, day=18, description="67 minutes of public community service in honor of Mandela", keywords=["mandela", "service", "action", "change"], priority=1),
            IndustryObservance(name="World Youth Skills Day", month=7, day=15, description="Youth mentorship, educational tutoring, and job readiness", keywords=["youth", "education", "mentorship", "skills"], priority=2),
            IndustryObservance(name="World Population Day", month=7, day=11, description="Addressing poverty alleviation and global resource equity", keywords=["poverty", "equity", "global", "resources"], priority=2),
            # August
            IndustryObservance(name="National Nonprofit Day", month=8, day=17, description="Celebrating the tireless work of charitable organizations nationwide", keywords=["nonprofit", "charity", "impact", "mission"], priority=1),
            IndustryObservance(name="World Humanitarian Day", month=8, day=19, description="Honoring aid workers delivering hope in crisis zones", keywords=["humanitarian", "courage", "relief", "aid"], priority=1),
            IndustryObservance(name="International Youth Day", month=8, day=12, description="Empowering youth advocates creating positive community change", keywords=["youth", "advocacy", "empowerment", "future"], priority=2),
            # September
            IndustryObservance(name="International Day of Charity", month=9, day=5, description="Inspiring charitable donations and mutual aid support", keywords=["charity", "generosity", "giving", "mutual aid"], priority=1),
            IndustryObservance(name="International Day of Peace", month=9, day=21, description="Promoting peacebuilding, nonviolence, and community harmony", keywords=["peace", "harmony", "community", "justice"], priority=2),
            IndustryObservance(name="National Suicide Prevention Week", month=9, day=10, description="Crisis resources, lifeline support, and compassionate intervention", keywords=["suicide prevention", "lifeline", "hope", "mental health"], priority=1),
            # October
            IndustryObservance(name="World Mental Health Day", month=10, day=10, description="Community wellness, counseling access, and empathy in action", keywords=["mental health", "wellness", "empathy", "care"], priority=1),
            IndustryObservance(name="World Food Day", month=10, day=16, description="Mobilizing holiday food pantry donations and meal packaging", keywords=["hunger", "food bank", "nutrition", "donation"], priority=1),
            IndustryObservance(name="International Day for the Eradication of Poverty", month=10, day=17, description="Tackling systemic poverty through education and housing", keywords=["poverty", "housing", "education", "dignity"], priority=2),
            # November
            IndustryObservance(name="National Philanthropy Day", month=11, day=15, description="Honoring the donors, foundations, and champions who fund our mission", keywords=["philanthropy", "donors", "gratitude", "support"], priority=1),
            IndustryObservance(name="Giving Tuesday", month=11, day=26, floating_rule="thanksgiving_+5", description="Global day of radical generosity and community fundraising", keywords=["giving tuesday", "donate", "fundraiser", "generosity"], priority=1),
            IndustryObservance(name="World Kindness Day", month=11, day=13, description="Small acts of kindness that transform neighborhoods", keywords=["kindness", "neighbor", "compassion", "love"], priority=2),
            # December
            IndustryObservance(name="Giving Tuesday (December Overflow)", month=12, day=1, floating_rule="thanksgiving_+5", description="Year-end fundraising and global generosity campaign", keywords=["giving tuesday", "donate", "fundraiser", "year end"], priority=1),
            IndustryObservance(name="International Volunteer Day", month=12, day=5, description="Heartfelt tribute to the volunteers who power our daily operations", keywords=["volunteer", "gratitude", "service", "celebration"], priority=1),
            IndustryObservance(name="Human Rights Day", month=12, day=10, description="Universal declaration of human rights and dignity for all", keywords=["human rights", "dignity", "justice", "equality"], priority=2),
        ],
        writing_guidelines=[
            "Center the human dignity, resilience, and lived experience of community members.",
            "Share specific, transparent impact metrics (e.g., '120 families sheltered this week').",
            "Offer clear, heartfelt invitations to get involved through donating, volunteering, or sharing.",
        ],
    ),

    # =========================================================================
    # 3. RESTAURANT & CAFÉ
    # =========================================================================
    IndustryType.RESTAURANT: IndustryProfile(
        id=IndustryType.RESTAURANT,
        display_name="Restaurant / Café",
        tone="Friendly, engaging, and conversational",
        voice="Welcoming, energetic, and promotional",
        focus_areas=[
            "Seasonal and daily menu specials",
            "Chef and kitchen staff spotlights",
            "Food safety, preparation, and culinary craft",
            "Customer appreciation and community dining",
            "Local sourcing and fresh ingredient stories",
            "Scratch kitchen cooking, specialty coffee, and café culture",
        ],
        recommended_hashtags=[
            "#Foodie",
            "#EatLocal",
            "#ChefSpecials",
            "#FarmToTable",
            "#CommunityDining",
            "#GoodEats",
            "#RestaurantLife",
            "#CafeVibes",
        ],
        observances=[
            # January
            IndustryObservance(name="National Spaghetti Day", month=1, day=4, description="Handmade pasta, slow-simmered bolognese, and garlic focaccia", keywords=["spaghetti", "pasta", "italian", "dinner"], priority=1),
            IndustryObservance(name="National Bagel Day", month=1, day=15, description="Fresh toasted bagels, whipped cream cheese, and smoked salmon", keywords=["bagel", "breakfast", "cafe", "coffee"], priority=1),
            IndustryObservance(name="National Pie Day", month=1, day=23, description="Flaky butter crusts, warm berry fillings, and savory pot pies", keywords=["pie", "bakery", "dessert", "comfort food"], priority=2),
            # February
            IndustryObservance(name="National Pizza Day", month=2, day=9, description="Wood-fired sourdough crusts, melted mozzarella, and basil", keywords=["pizza", "woodfired", "cheesy", "dinner"], priority=1),
            IndustryObservance(name="Valentine's Day", month=2, day=14, description="Romantic candlelit dining, prix fixe tasting menus, and wine pairings", keywords=["valentines", "date night", "romantic", "dinner"], priority=1),
            IndustryObservance(name="National Drink Wine Day", month=2, day=18, description="Spotlighting estate vintages, reserve bottles, and sommelier flights", keywords=["wine", "sommelier", "wine flight", "pairing"], priority=1),
            # March
            IndustryObservance(name="National Pancake Day", month=3, day=3, description="Fluffy buttermilk pancakes, pure maple syrup, and fresh berries", keywords=["pancakes", "brunch", "breakfast", "sweet"], priority=1),
            IndustryObservance(name="St. Patrick's Day", month=3, day=17, description="Traditional corned beef, Irish soda bread, and celebratory draughts", keywords=["st patricks", "irish", "comfort food", "beer"], priority=1),
            IndustryObservance(name="International Waffle Day", month=3, day=25, description="Crispy Belgian waffles, whipped butter, and seasonal fruit compote", keywords=["waffles", "brunch", "belgian waffle", "cafe"], priority=2),
            # April
            IndustryObservance(name="National Sourdough Day", month=4, day=2, description="Naturally fermented sourdough loaves, crisp crust, and artisan crumb", keywords=["sourdough", "bread", "artisan", "bakery"], priority=1),
            IndustryObservance(name="National Burrito Day", month=4, day=2, floating_rule="1st_thu_apr", description="Stuffed mission burritos, roasted salsa verde, and queso fresco", keywords=["burrito", "mexican", "lunch special", "flavor"], priority=2),
            IndustryObservance(name="National Picnic Day", month=4, day=23, description="Artisanal takeout picnic baskets, charcuterie, and chilled rosé", keywords=["picnic", "takeout", "charcuterie", "spring"], priority=1),
            # May
            IndustryObservance(name="Cinco de Mayo", month=5, day=5, description="Street tacos, fresh guacamole, scratch margaritas, and fiesta specials", keywords=["cinco de mayo", "tacos", "margarita", "specials"], priority=1),
            IndustryObservance(name="Mother's Day", month=5, day=10, floating_rule="2nd_sun_may", description="Lavish Mother's Day brunch buffet, mimosas, and family dining", keywords=["mothers day", "brunch", "family", "mimosas"], priority=1),
            IndustryObservance(name="National Pizza Party Day", month=5, day=15, floating_rule="3rd_fri_may", description="Sharing artisanal pies, craft beers, and patio gatherings", keywords=["pizza", "patio", "craft beer", "weekend"], priority=1),
            IndustryObservance(name="National Burger Day", month=5, day=28, description="Gourmet smash burgers, melted cheddar, brioche, and hand-cut fries", keywords=["burger", "smashburger", "dinner", "specials"], priority=1),
            # June
            IndustryObservance(name="National Donut Day", month=6, day=5, floating_rule="1st_fri_jun", description="Warm glazed donuts, brioche pastries, and morning espresso pairings", keywords=["donuts", "bakery", "espresso", "sweet"], priority=1),
            IndustryObservance(name="Father's Day", month=6, day=21, floating_rule="3rd_sun_jun", description="Prime cut steaks, smoked ribs, craft beer flights, and patio dining", keywords=["fathers day", "steak", "bbq", "beer"], priority=1),
            IndustryObservance(name="Summer Solstice / Patio Season", month=6, day=21, description="Celebrating longest day of the year on our sunlit outdoor patio", keywords=["patio", "summer", "cocktails", "sunshine"], priority=1),
            # July
            IndustryObservance(name="Independence Day", month=7, day=4, description="Patriotic barbecue specials, cold brew, and holiday weekend hours", keywords=["4th of july", "bbq", "holiday", "patio"], priority=1),
            IndustryObservance(name="National French Fry Day", month=7, day=12, description="Crispy truffle parmesan fries, house-made dipping aiolis, and bites", keywords=["french fries", "truffle", "appetizer", "crunchy"], priority=2),
            IndustryObservance(name="National Ice Cream Day", month=7, day=19, floating_rule="3rd_sun_jul", description="House-churned artisanal gelato, ice cream affogatos, and sundaes", keywords=["ice cream", "gelato", "dessert", "summer"], priority=1),
            # August
            IndustryObservance(name="International Beer Day", month=8, day=7, floating_rule="1st_fri_aug", description="Spotlighting local microbreweries, IPA taps, and cold pints", keywords=["craft beer", "brewery", "taps", "happy hour"], priority=1),
            IndustryObservance(name="National Chocolate Chip Cookie Day", month=8, day=4, description="Fresh-from-the-oven chocolate chip cookies with flaky sea salt", keywords=["cookie", "chocolate chip", "fresh baked", "bakery"], priority=2),
            IndustryObservance(name="National Waffle Day", month=8, day=24, description="Golden malted waffles, buttermilk fried chicken, and hot honey drizzle", keywords=["chicken and waffles", "brunch", "comfort food", "sweet and savory"], priority=1),
            # September
            IndustryObservance(name="Labor Day Weekend Specials", month=9, day=7, floating_rule="1st_mon_sep", description="Relaxed holiday brunch, smoked barbecue, and late summer dining", keywords=["labor day", "brunch", "weekend", "patio"], priority=1),
            IndustryObservance(name="National Cheeseburger Day", month=9, day=18, description="Double smash patties, aged cheddar, secret sauce, and pickle chips", keywords=["cheeseburger", "lunch special", "comfort food", "savory"], priority=2),
            IndustryObservance(name="National Coffee Day", month=9, day=29, description="Celebrating single-origin roasts, pour-overs, and barista latte art", keywords=["coffee", "latte art", "espresso", "cafe"], priority=1),
            # October
            IndustryObservance(name="International Coffee Day", month=10, day=1, description="Honoring coffee growers, fair trade beans, and morning ritual brew", keywords=["international coffee day", "specialty coffee", "barista", "brew"], priority=1),
            IndustryObservance(name="National Taco Day", month=10, day=4, description="Authentic birria tacos, carnitas, consommé, and lime wedges", keywords=["tacos", "birria", "dinner", "specials"], priority=1),
            IndustryObservance(name="National Dessert Day", month=10, day=14, description="Tiramisu, molten lava cakes, and seasonal fruit tarts", keywords=["dessert", "tiramisu", "sweet tooth", "pastry"], priority=2),
            IndustryObservance(name="Halloween Festive Dining", month=10, day=31, description="Spooky cocktail elixirs, pumpkin spice treats, and festive dining", keywords=["halloween", "cocktails", "pumpkin", "spooky"], priority=1),
            # November
            IndustryObservance(name="National Sandwich Day", month=11, day=3, description="Artisanal focaccia paninis, stacked club sandwiches, and pickles", keywords=["sandwich", "panini", "lunch", "deli"], priority=1),
            IndustryObservance(name="National Cappuccino Day", month=11, day=8, description="Velvety microfoam, dusted cocoa, and rich morning espresso", keywords=["cappuccino", "espresso", "latte", "cafe"], priority=2),
            IndustryObservance(name="National Espresso Day", month=11, day=23, description="Double shots of dark crema espresso and afternoon pick-me-ups", keywords=["espresso", "coffee", "caffeine", "cafe"], priority=1),
            IndustryObservance(name="Small Business Saturday", month=11, day=28, floating_rule="thanksgiving_+2", description="Thank you for supporting your neighborhood scratch kitchen & café", keywords=["shopsmall", "local business", "neighborhood", "supportlocal"], priority=1),
            # December
            IndustryObservance(name="National Cookie Day", month=12, day=4, description="Holiday cookie gift boxes, gingerbread, and peppermint shortbread", keywords=["cookies", "holiday bakery", "gingerbread", "sweet"], priority=1),
            IndustryObservance(name="National Pastry Day", month=12, day=9, description="Flaky croissants, fruit danishes, and morning laminated pastries", keywords=["pastry", "croissant", "bakery", "cafe"], priority=2),
            IndustryObservance(name="National Hot Chocolate Day", month=12, day=31, description="Rich Belgian hot cocoa, toasted marshmallows, and cozy winter warmth", keywords=["hot chocolate", "cocoa", "winter", "cozy"], priority=1),
            IndustryObservance(name="New Year's Eve Prix Fixe", month=12, day=31, description="Champagne toast, celebratory chef tasting menu, and midnight countdown", keywords=["new years eve", "champagne", "dinner", "celebration"], priority=1),
        ],
        writing_guidelines=[
            "Evoke appetizing sensory details: sizzling pans, fresh aromas, flaky textures, and inviting ambience.",
            "Create anticipation around seasonal harvests, limited menu drops, and weekend chef specials.",
            "Foster community by inviting diners to tag friends, reserve tables, and make dining memories.",
        ],
    ),

    # =========================================================================
    # 4. LAW OFFICE & LEGAL SERVICES
    # =========================================================================
    IndustryType.LAW_OFFICE: IndustryProfile(
        id=IndustryType.LAW_OFFICE,
        display_name="Law Office / Legal Services",
        tone="Professional, reassuring, and informative",
        voice="Authoritative, trustworthy, and clear",
        focus_areas=[
            "Newly enacted statutes, effective dates, and statutory compliance",
            "Contractual protections, commercial governance, and liability mitigation",
            "Appellate court decisions, binding precedents, and regulatory rulings",
            "Individual rights, family protections, and estate planning peace of mind",
            "Clear educational legal guidance distinguishing proposed bills from law",
        ],
        recommended_hashtags=[
            "#LegalInsights",
            "#KnowYourRights",
            "#LawOffice",
            "#LegalUpdate",
            "#ComplianceAlert",
            "#LegalGuidance",
            "#RuleOfLaw",
        ],
        observances=[
            # January
            IndustryObservance(name="Emancipation Proclamation Anniversary", month=1, day=1, description="Historic milestone in constitutional rights and liberty", keywords=["constitution", "freedom", "history", "rights"], priority=1),
            IndustryObservance(name="Law Enforcement Appreciation Day", month=1, day=9, description="Honoring officers, bailiffs, and criminal justice professionals", keywords=["justice", "court", "law enforcement", "officers"], priority=2),
            IndustryObservance(name="Martin Luther King Jr. Day", month=1, day=19, floating_rule="3rd_mon_jan", description="Reflecting on civil rights jurisprudence and equal protection", keywords=["civil rights", "equal protection", "justice", "constitution"], priority=1),
            # February
            IndustryObservance(name="National Freedom Day", month=2, day=1, description="Celebrating constitutional freedom under the 13th Amendment", keywords=["freedom", "constitution", "amendment", "rights"], priority=1),
            IndustryObservance(name="Rosa Parks Day", month=2, day=4, description="Pivotal civil rights litigation challenging segregation laws", keywords=["civil rights", "litigation", "equality", "courts"], priority=2),
            IndustryObservance(name="World Day of Social Justice", month=2, day=20, description="Equal protection of the laws, fair trials, and systemic equity", keywords=["social justice", "equal rights", "due process", "fairness"], priority=1),
            # March
            IndustryObservance(name="International Women’s Day", month=3, day=8, description="Women's legal equality, workplace statutes, and civil protections", keywords=["women", "equality", "workplace", "employment law"], priority=1),
            IndustryObservance(name="International Day for the Elimination of Racial Discrimination", month=3, day=21, description="Combating discrimination under civil rights law", keywords=["discrimination", "civil rights", "compliance", "law"], priority=1),
            IndustryObservance(name="World Backup Day", month=3, day=31, description="Data privacy, cybersecurity compliance, and client privilege", keywords=["cyber law", "privacy", "data protection", "confidentiality"], priority=2),
            # April
            IndustryObservance(name="International Day for Mine Awareness", month=4, day=4, description="International humanitarian law and civilian protections", keywords=["international law", "treaties", "protection", "justice"], priority=2),
            IndustryObservance(name="World Intellectual Property Day", month=4, day=26, description="Protecting trademarks, patents, copyrights, and trade secrets", keywords=["intellectual property", "trademarks", "copyrights", "patents", "ip"], priority=1),
            IndustryObservance(name="Workers' Memorial Day", month=4, day=28, description="Workplace safety statutes, OSHA regulations, and worker protections", keywords=["workers comp", "osha", "labor law", "employment"], priority=1),
            # May
            IndustryObservance(name="Law Day", month=5, day=1, description="Nationwide celebration of the rule of law and constitutional order", keywords=["law day", "rule of law", "justice", "legal system"], priority=1),
            IndustryObservance(name="World Press Freedom Day", month=5, day=3, description="First Amendment protections, free speech, and constitutional rights", keywords=["first amendment", "free speech", "constitution", "press"], priority=1),
            IndustryObservance(name="International Day of Families", month=5, day=15, description="Family law protections, estate planning, and child custody safeguards", keywords=["family law", "estate planning", "custody", "probate"], priority=1),
            # June
            IndustryObservance(name="World Day Against Child Labor", month=6, day=12, description="Enforcing child protection statutes and statutory labor standards", keywords=["labor law", "child protection", "statutes", "compliance"], priority=2),
            IndustryObservance(name="World Refugee Day", month=6, day=20, description="Immigration law, asylum protections, and international due process", keywords=["immigration", "asylum", "refugee", "due process"], priority=1),
            IndustryObservance(name="UN Charter Day", month=6, day=26, description="Founding document of international law and sovereign dispute resolution", keywords=["un charter", "international law", "treaty", "dispute"], priority=2),
            # July
            IndustryObservance(name="World Population Day", month=7, day=11, description="Legal protections, human rights covenants, and civic equality", keywords=["human rights", "civil liberties", "equality", "law"], priority=2),
            IndustryObservance(name="World Day for International Justice", month=7, day=17, description="Honoring international criminal justice and global rule of law", keywords=["international justice", "icc", "courts", "prosecution"], priority=1),
            IndustryObservance(name="Nelson Mandela International Day", month=7, day=18, description="Civil rights leadership and peaceful advocacy for equality", keywords=["civil rights", "equality", "justice", "human rights"], priority=1),
            # August
            IndustryObservance(name="International Day of the World’s Indigenous Peoples", month=8, day=9, description="Tribal sovereignty, treaty law, and indigenous rights", keywords=["tribal law", "sovereignty", "indigenous", "treaties"], priority=1),
            IndustryObservance(name="World Humanitarian Day", month=8, day=19, description="Humanitarian law, international conventions, and legal aid", keywords=["humanitarian law", "legal aid", "justice", "conventions"], priority=1),
            IndustryObservance(name="International Day for the Remembrance of the Slave Trade", month=8, day=23, description="Abolition legal history and the evolution of civil liberties", keywords=["civil liberties", "history", "equal protection", "law"], priority=2),
            # September
            IndustryObservance(name="International Day of Democracy", month=9, day=15, description="Voting rights statutes, civic participation, and constitutional law", keywords=["voting rights", "democracy", "constitutional", "elections"], priority=1),
            IndustryObservance(name="Constitution Day and Citizenship Day", month=9, day=17, description="Commemorating the signing of the U.S. Constitution in 1787", keywords=["constitution", "citizenship", "rights", "founding"], priority=1),
            IndustryObservance(name="International Day of Peace", month=9, day=21, description="Dispute resolution, mediation, arbitration, and rule of law", keywords=["mediation", "arbitration", "dispute resolution", "peace"], priority=2),
            IndustryObservance(name="International Day of Sign Languages", month=9, day=23, description="Americans with Disabilities Act (ADA) and equal court access", keywords=["ada", "accessibility", "disability rights", "court access"], priority=2),
            # October
            IndustryObservance(name="International Day of Non-Violence", month=10, day=2, description="Peaceful civil rights advocacy and constitutional justice", keywords=["civil rights", "peace", "justice", "advocacy"], priority=2),
            IndustryObservance(name="World Standards Day", month=10, day=14, description="Regulatory compliance, ethical standards, and legal best practices", keywords=["compliance", "regulations", "ethics", "standards"], priority=2),
            IndustryObservance(name="National Pro Bono Week", month=10, day=20, floating_rule="3rd_week_oct", description="Honoring volunteer lawyers expanding equal access to justice", keywords=["pro bono", "legal aid", "access to justice", "volunteers"], priority=1),
            IndustryObservance(name="United Nations Day", month=10, day=24, description="International law, multilateral treaties, and global jurisprudence", keywords=["united nations", "international law", "treaties", "global"], priority=2),
            # November
            IndustryObservance(name="World Freedom Day", month=11, day=9, description="Democratic rule of law and constitutional protections against overreach", keywords=["freedom", "rule of law", "constitution", "civil rights"], priority=1),
            IndustryObservance(name="International Day for Tolerance", month=11, day=16, description="Anti-discrimination statutes, equal protection, and fair employment", keywords=["anti-discrimination", "equal protection", "employment law", "civil rights"], priority=1),
            IndustryObservance(name="World Philosophy Day", month=11, day=19, floating_rule="3rd_thu_nov", description="Roots of legal ethics, jurisprudence, and moral principles in law", keywords=["jurisprudence", "ethics", "legal philosophy", "principles"], priority=2),
            # December
            IndustryObservance(name="International Day for the Abolition of Slavery", month=12, day=2, description="Combating labor trafficking and human rights violations", keywords=["trafficking", "labor law", "human rights", "criminal law"], priority=2),
            IndustryObservance(name="Human Rights Day", month=12, day=10, description="Universal Declaration of Human Rights and fundamental freedoms", keywords=["human rights", "civil liberties", "due process", "freedoms"], priority=1),
            IndustryObservance(name="International Human Solidarity Day", month=12, day=20, description="Access to justice, equal legal representation, and dignity under law", keywords=["equal justice", "representation", "due process", "solidarity"], priority=1),
        ],
        writing_guidelines=[
            "Distinguish proposed legislation from enacted, effective laws clearly.",
            "Break down complex legal jargon into understandable, actionable insights.",
            "Include responsible informational disclosures (educational content, not individualized legal advice).",
        ],
    ),

    # =========================================================================
    # 5. REAL ESTATE & PROPERTY MANAGEMENT
    # =========================================================================
    IndustryType.REAL_ESTATE: IndustryProfile(
        id=IndustryType.REAL_ESTATE,
        display_name="Real Estate",
        tone="Knowledgeable, welcoming, and high-trust",
        voice="Approachable, aspirational, and clear",
        focus_areas=[
            "Residential and commercial property listings and virtual walkthroughs",
            "Local neighborhood spotlights, school districts, and community lifestyle",
            "Buyer and seller tips, mortgage navigation, and closing milestones",
            "Seasonal home staging, curb appeal, and interior design trends",
            "Fair Housing compliance, market stats, and investment insights",
        ],
        recommended_hashtags=[
            "#RealEstate",
            "#DreamHome",
            "#HomeSweetHome",
            "#OpenHouse",
            "#RealEstateTips",
            "#PropertyListing",
            "#NeighborhoodLiving",
        ],
        observances=[
            # January
            IndustryObservance(name="National Clean Off Your Desk Day", month=1, day=12, floating_rule="2nd_mon_jan", description="Organizing paperwork and tax documents for upcoming home closings", keywords=["paperwork", "closing", "real estate", "organized"], priority=1),
            IndustryObservance(name="National Vision Board Day", month=1, day=10, floating_rule="2nd_sat_jan", description="Visualizing your dream home and financial milestone goals", keywords=["dream home", "homeowner", "goals", "vision"], priority=2),
            IndustryObservance(name="National Spouses Day", month=1, day=26, description="Finding the perfect home layout tailored for growing families", keywords=["family home", "buyers", "home search", "lifestyle"], priority=1),
            # February
            IndustryObservance(name="National Home Warranty Day", month=2, day=10, description="Protecting buyers with comprehensive home warranties and inspection peace of mind", keywords=["home warranty", "inspection", "protection", "homeownership"], priority=1),
            IndustryObservance(name="Valentine's Day (Love Where You Live)", month=2, day=14, description="Falling in love with your dream neighborhood and home spaces", keywords=["love where you live", "neighborhood", "home sweet home", "curb appeal"], priority=1),
            IndustryObservance(name="World Day of Social Justice (Housing For All)", month=2, day=20, description="Advocating for fair housing access and inclusive homeownership opportunities", keywords=["fair housing", "equality", "homes for all", "community"], priority=2),
            # March
            IndustryObservance(name="Spring Home Prep & Inspection Week", month=3, day=15, description="Essential spring curb appeal, gutter maintenance, and HVAC servicing checklist", keywords=["curb appeal", "maintenance", "spring home", "inspection"], priority=1),
            IndustryObservance(name="International Day of Happiness", month=3, day=20, description="Celebrating the pure joy of receiving the keys to your first home", keywords=["keys", "new home", "happy homeowners", "closing day"], priority=1),
            IndustryObservance(name="National Virtual Vacation Day", month=3, day=30, description="Highlighting vacation rental investment properties and resort second homes", keywords=["vacation home", "airbnb", "investment property", "real estate investing"], priority=2),
            # April
            IndustryObservance(name="Fair Housing Month", month=4, day=1, is_month_long=True, description="Upholding the landmark Fair Housing Act ensuring equal housing opportunities for everyone", keywords=["fair housing", "hud", "equal opportunity", "community"], priority=1),
            IndustryObservance(name="National Pet Day", month=4, day=11, description="Highlighting pet-friendly properties, fenced yards, and nearby dog parks", keywords=["pet friendly", "fenced yard", "dogs", "lifestyle"], priority=1),
            IndustryObservance(name="Earth Day (Energy Efficient Homes)", month=4, day=22, description="Eco-friendly living, solar panels, energy audits, and green home value", keywords=["green home", "solar", "energy efficient", "sustainability"], priority=2),
            # May
            IndustryObservance(name="National Moving Month", month=5, day=1, is_month_long=True, description="Stress-free moving checklist, packing hacks, and trusted local movers", keywords=["moving tips", "relocation", "packing hacks", "new home"], priority=1),
            IndustryObservance(name="National Homeowner's Day", month=5, day=15, description="Honoring the pride of homeownership and building generational equity", keywords=["homeowner", "equity", "wealth", "home value"], priority=1),
            IndustryObservance(name="Memorial Day Weekend Open Houses", month=5, day=25, floating_rule="last_mon_may", description="Kicking off peak summer home shopping season with holiday open houses", keywords=["open house", "house hunting", "summer real estate", "listings"], priority=1),
            # June
            IndustryObservance(name="National Homeownership Month", month=6, day=1, is_month_long=True, description="Celebrating the American dream of homeownership and first-time buyer grants", keywords=["homeownership month", "first time buyer", "down payment", "dream home"], priority=1),
            IndustryObservance(name="Summer Solstice (Outdoor Living Spaces)", month=6, day=21, description="Showcasing backyards, covered patios, fire pits, and pool staging", keywords=["patio", "backyard", "outdoor living", "summer home"], priority=1),
            IndustryObservance(name="National Beautiful Yard Month", month=6, day=15, is_month_long=True, description="Curb appeal landscape tips that instantly boost appraisal value", keywords=["curb appeal", "landscaping", "home value", "gardening"], priority=2),
            # July
            IndustryObservance(name="National Barbecue Day (Backyard Grilling)", month=7, day=4, description="Touring homes with outdoor gourmet kitchens and entertaining decks", keywords=["outdoor kitchen", "backyard", "summer home", "entertaining"], priority=1),
            IndustryObservance(name="World Population Day (Urban Real Estate)", month=7, day=11, description="Navigating urban condo living, walkability scores, and transit access", keywords=["condo", "urban living", "walkability", "downtown"], priority=2),
            IndustryObservance(name="National Parents' Day", month=7, day=26, floating_rule="4th_sun_jul", description="Finding homes with mother-in-law suites, multigenerational layouts, and privacy", keywords=["multigenerational", "family home", "layout", "spacious"], priority=2),
            # August
            IndustryObservance(name="National Thrift Shop Day (Home Staging on a Budget)", month=8, day=17, description="Vintage finds and clever upcycling tips to stage luxury rooms affordably", keywords=["staging", "interior design", "budget decor", "home staging"], priority=1),
            IndustryObservance(name="World Humanitarian Day (Housing Nonprofits)", month=8, day=19, description="Realtor volunteer efforts supporting affordable community housing builds", keywords=["habitat for humanity", "community housing", "affordable housing", "realtors"], priority=2),
            IndustryObservance(name="Back to School / Top School Districts", month=8, day=25, description="Spotlighting prime family neighborhoods with top-rated public school districts", keywords=["school districts", "family neighborhood", "relocation", "education"], priority=1),
            # September
            IndustryObservance(name="Fall Real Estate Market Kickoff", month=9, day=8, description="Navigating late summer inventory, interest rate shifts, and motivated sellers", keywords=["fall market", "real estate market", "interest rates", "buyers market"], priority=1),
            IndustryObservance(name="National Tradesmen Day (Trusted Contractors)", month=9, day=18, floating_rule="3rd_fri_sep", description="Connecting our buyers with verified electricians, plumbers, and roofers", keywords=["contractors", "home inspection", "renovation", "repairs"], priority=2),
            IndustryObservance(name="National Clean Up the World Weekend", month=9, day=20, floating_rule="3rd_sat_sep", description="Neighborhood curb appeal cleanup and community pride spotlights", keywords=["neighborhood", "community pride", "cleanup", "homeowners"], priority=2),
            # October
            IndustryObservance(name="World Habitat Day", month=10, day=5, floating_rule="1st_mon_oct", description="Affordable, sustainable, and resilient shelter for communities worldwide", keywords=["habitat", "housing for all", "community", "shelter"], priority=1),
            IndustryObservance(name="World Architecture Day", month=10, day=5, floating_rule="1st_mon_oct", description="Spotlighting architectural styles: Mid-century modern, Craftsman, and Modern Farmhouse", keywords=["architecture", "craftsman", "mid century", "design"], priority=1),
            IndustryObservance(name="Halloween Neighborhood Trick-or-Treat Safety", month=10, day=31, description="Family-friendly walkable neighborhoods, festive porch decor, and community events", keywords=["halloween", "neighborhood", "porch decor", "walkable"], priority=2),
            # November
            IndustryObservance(name="Veterans Day (VA Loan Milestones)", month=11, day=11, description="Honoring military service members and guiding families through $0-down VA loan benefits", keywords=["va loan", "veterans", "military relocation", "home financing"], priority=1),
            IndustryObservance(name="America Recycles Day (Eco-Friendly Home Renovation)", month=11, day=15, description="Energy-efficient window upgrades, insulation, and smart home tax credits", keywords=["energy tax credit", "smart home", "eco living", "renovation"], priority=2),
            IndustryObservance(name="Thanksgiving Cozy Spaces", month=11, day=26, floating_rule="thanksgiving", description="Gathering in spacious kitchens and formal dining rooms to give thanks", keywords=["thanksgiving", "home sweet home", "cozy home", "kitchen"], priority=1),
            # December
            IndustryObservance(name="Pretend to Be a Time Traveler Day (Historic Homes)", month=12, day=8, description="Touring historic brick estates and Victorian restorations with timeless character", keywords=["historic homes", "victorian", "character home", "architecture"], priority=2),
            IndustryObservance(name="National Cookie Day (Open House Staging)", month=12, day=4, description="The irresistible aroma of warm fresh-baked cookies during holiday home tours", keywords=["open house", "staging tips", "fresh baked", "welcoming"], priority=1),
            IndustryObservance(name="Year-End Real Estate Tax Deductions", month=12, day=20, description="Year-end mortgage interest, property tax deductions, and closing before December 31", keywords=["tax deduction", "closing", "year end", "financial planning"], priority=1),
        ],
        writing_guidelines=[
            "Uphold Fair Housing Act principles; never reference protected classes or discriminatory preferences.",
            "Highlight neighborhood lifestyle, proximity to amenities, and architectural charm.",
            "Celebrate client milestones and new homeowners with warm, celebratory congratulations.",
        ],
    ),

    # =========================================================================
    # 6. E-COMMERCE & RETAIL
    # =========================================================================
    IndustryType.ECOMMERCE_RETAIL: IndustryProfile(
        id=IndustryType.ECOMMERCE_RETAIL,
        display_name="E-commerce / Retail",
        tone="Trendy, energetic, and customer-centric",
        voice="Engaging, promotional, and vibrant",
        focus_areas=[
            "New product arrivals, seasonal collections, and unboxing highlights",
            "Flash sales, bundle discounts, holiday shopping, and limited-edition drops",
            "Customer reviews, user-generated styling photos, and community favorites",
            "Behind-the-scenes packaging, artisan craftsmanship, and sustainable shipping",
            "Seamless shopping experience, gift guides, and customer appreciation",
        ],
        recommended_hashtags=[
            "#ShopSmall",
            "#RetailTherapy",
            "#EcommerceDeals",
            "#NewArrivals",
            "#ShopTheLook",
            "#HolidayShopping",
            "#OnlineShopping",
        ],
        observances=[
            # January
            IndustryObservance(name="National Hobby Month", month=1, day=5, is_month_long=True, description="Fueling creative hobbies, DIY crafts, and fresh new year passions", keywords=["hobby", "new year", "shop hobbies", "creative"], priority=1),
            IndustryObservance(name="National Spouses Day (Couples Shopping)", month=1, day=26, description="Thoughtful his-and-hers gift sets and couple anniversary favorites", keywords=["gift ideas", "spouses day", "couples gifts", "retail love"], priority=2),
            IndustryObservance(name="National Puzzle Day", month=1, day=29, description="Promoting board games, brain teasers, and cozy weekend indoor entertainment", keywords=["puzzle", "games", "ecommerce fun", "shop games"], priority=2),
            # February
            IndustryObservance(name="Valentine's Day Gift Guide", month=2, day=14, description="Curated gift bundles, luxury treats, and guaranteed holiday shipping dates", keywords=["valentines gifts", "gift guide", "romantic", "shop online"], priority=1),
            IndustryObservance(name="Random Acts of Kindness Day (Customer Appreciation)", month=2, day=17, description="Surprise order upgrades, free sample inserts, and loyalty reward perks", keywords=["customer love", "kindness day", "free gift", "loyalty"], priority=1),
            IndustryObservance(name="Presidents' Day Long Weekend Sale", month=2, day=16, floating_rule="3rd_mon_feb", description="Exclusive site-wide discounts and clearance markdowns on winter inventory", keywords=["presidents day sale", "discount", "clearance", "sale"], priority=1),
            # March
            IndustryObservance(name="International Women’s Day (Women-Led Brands)", month=3, day=8, description="Spotlighting female artisans, women founders, and female-owned product lines", keywords=["women owned", "female founder", "artisan", "shop local"], priority=1),
            IndustryObservance(name="National Dress Day", month=3, day=6, description="Spring fashion arrivals, pastel tones, floral prints, and wardrobe refresh", keywords=["spring fashion", "dresses", "ootd", "shop the look"], priority=2),
            IndustryObservance(name="Spring Cleaning Sale", month=3, day=21, description="Home organization essentials, storage solutions, and kitchen restocks", keywords=["spring cleaning", "home organization", "declutter", "shop home"], priority=1),
            # April
            IndustryObservance(name="National Pet Day (Pet Merch & Treats)", month=4, day=11, description="Bestselling pet toys, organic treats, stylish collars, and pet apparel", keywords=["pet products", "dog accessories", "cat lovers", "shop pets"], priority=1),
            IndustryObservance(name="Earth Day (Sustainable Packaging)", month=4, day=22, description="100% biodegradable mailers, eco-friendly goods, and carbon-neutral shipping", keywords=["eco friendly", "sustainable shopping", "zero waste", "green products"], priority=1),
            IndustryObservance(name="World Book Day", month=4, day=23, description="Spotlighting journals, book accessories, reading lights, and literary goods", keywords=["book lovers", "stationery", "journaling", "cozy reads"], priority=2),
            # May
            IndustryObservance(name="National Small Business Week", month=5, day=4, floating_rule="1st_mon_may", description="Celebrating independent retailers, handcrafted makers, and loyal community patrons", keywords=["small business week", "shopsmall", "makers", "support local"], priority=1),
            IndustryObservance(name="Mother's Day Gift Rush", month=5, day=10, floating_rule="2nd_sun_may", description="Express shipping deadline, pampering gift sets, and handwritten gift notes", keywords=["mothers day gifts", "gift sets", "mom gifts", "order deadline"], priority=1),
            IndustryObservance(name="Memorial Day Summer Kickoff Sale", month=5, day=25, floating_rule="last_mon_may", description="Major seasonal holiday savings, outdoor living merch, and summer clearance", keywords=["memorial day sale", "holiday sale", "summer deals", "savings"], priority=1),
            # June
            IndustryObservance(name="National Donut Day (Fun Foodie Merch)", month=6, day=5, floating_rule="1st_fri_jun", description="Sweet-themed promotional discounts, fun merchandise, and weekend treats", keywords=["donut day", "sweet retail", "fun shopping", "promos"], priority=2),
            IndustryObservance(name="Father's Day Gift Guide", month=6, day=21, floating_rule="3rd_sun_jun", description="Grooming essentials, rugged outdoor gear, personalized watches, and gadgets", keywords=["fathers day gifts", "dad gifts", "gift guide", "gadgets"], priority=1),
            IndustryObservance(name="National Selfie Day (User-Generated Content)", month=6, day=21, description="Tag us wearing your purchases to be featured on our official store feed", keywords=["selfie day", "ugc", "customer spotlight", "shop the look"], priority=1),
            # July
            IndustryObservance(name="Summer Prime Day / Mid-Year Mega Sale", month=7, day=14, description="Mid-summer flash sales, 48-hour blowout pricing, and VIP customer early access", keywords=["prime day", "flash sale", "mega deals", "online shopping"], priority=1),
            IndustryObservance(name="World Emoji Day (Interactive Social Promo)", month=7, day=17, description="Drop your favorite shopping emoji below to unlock an exclusive discount code", keywords=["emoji day", "interactive", "discount code", "fun retail"], priority=2),
            IndustryObservance(name="National Hammock Day (Outdoor Relaxation Merch)", month=7, day=22, description="Camping gear, backyard relaxation hammocks, beach blankets, and coolers", keywords=["summer gear", "outdoor living", "relaxation", "shop outdoor"], priority=2),
            # August
            IndustryObservance(name="Back to School Shopping Rush", month=8, day=10, description="Backpacks, tech accessories, study stationery, dorm decor, and student deals", keywords=["back to school", "dorm decor", "stationery", "school supplies"], priority=1),
            IndustryObservance(name="National Thrift Shop Day (Circular Fashion)", month=8, day=17, description="Vintage collections, upcycled fashion drops, and sustainable resale finds", keywords=["vintage", "upcycled", "circular fashion", "sustainable style"], priority=2),
            IndustryObservance(name="National Dog Day (Pet Collection Spotlight)", month=8, day=26, description="Dog gear, matching owner-and-pet bandanas, and durable outdoor leashes", keywords=["national dog day", "pet gear", "shop for dogs", "pet accessories"], priority=1),
            # September
            IndustryObservance(name="Labor Day End-of-Summer Clearance", month=9, day=7, floating_rule="1st_mon_sep", description="Final markdown clearance on warm-weather collections before autumn restocks", keywords=["labor day sale", "clearance sale", "end of summer", "discounts"], priority=1),
            IndustryObservance(name="National Online Learning Day (Digital Products & Books)", month=9, day=15, description="E-books, workbooks, creative courses, and desk productivity essentials", keywords=["digital downloads", "learning", "desk accessories", "productivity"], priority=2),
            IndustryObservance(name="Fall Autumn Collection Launch", month=9, day=22, description="Warm knits, amber candles, cozy throws, and autumn home essentials drop", keywords=["autumn collection", "cozy vibes", "sweater weather", "fall arrivals"], priority=1),
            # October
            IndustryObservance(name="National Savings Day", month=10, day=12, description="Smart budget bundles, seasonal markdown previews, and free shipping promos", keywords=["savings day", "shop smart", "retail deals", "bundle discounts"], priority=1),
            IndustryObservance(name="National Checklist Day (Holiday Shopping Early Prep)", month=10, day=30, description="Beating the holiday delivery rush with early layaway and gift checklists", keywords=["shopping checklist", "holiday prep", "early gifts", "retail ready"], priority=2),
            IndustryObservance(name="Halloween Flash Sale", month=10, day=31, description="Spooky 24-hour flash sale, seasonal candy gifts, and mystery box offerings", keywords=["halloween sale", "spooky savings", "flash sale", "mystery box"], priority=1),
            # November
            IndustryObservance(name="Singles' Day Global Shopping Festival", month=11, day=11, description="Global e-commerce extravaganza treating yourself to wishlist favorites", keywords=["singles day", "11 11 sale", "treat yourself", "ecommerce rush"], priority=1),
            IndustryObservance(name="Black Friday", month=11, day=27, floating_rule="black_friday", description="Our biggest annual sale event with doorbuster markdowns across all categories", keywords=["black friday", "doorbusters", "holiday deals", "black friday sale"], priority=1),
            IndustryObservance(name="Small Business Saturday", month=11, day=28, floating_rule="thanksgiving_+2", description="Celebrate independent makers and direct-to-consumer craftsmanship", keywords=["shopsmall", "small business saturday", "support makers", "independent"], priority=1),
            IndustryObservance(name="Cyber Monday", month=11, day=30, floating_rule="cyber_monday", description="Unbeatable 24-hour online mega deals, site-wide discounts, and free shipping", keywords=["cyber monday", "online shopping", "cyber week", "mega deals"], priority=1),
            # December
            IndustryObservance(name="Green Monday Peak Holiday Rush", month=12, day=14, description="Peak online shopping day with guaranteed pre-Christmas standard delivery", keywords=["green monday", "holiday shopping", "delivery guaranteed", "retail rush"], priority=1),
            IndustryObservance(name="Free Shipping Day", month=12, day=18, description="Zero shipping fees on all orders nationwide with guaranteed holiday arrival", keywords=["free shipping day", "free delivery", "holiday orders", "last minute gifts"], priority=1),
            IndustryObservance(name="Boxing Day Post-Holiday Clearance", month=12, day=26, description="End-of-year clearance blowout and gift card redemption event", keywords=["boxing day sale", "clearance blowout", "year end sale", "gift cards"], priority=1),
        ],
        writing_guidelines=[
            "Lead with clear product benefits, sensory appeal, and distinct value propositions.",
            "Include clear, non-pushy calls to action (e.g. 'Explore collection link in bio', 'Tap to shop').",
            "Clearly specify promotion expiration dates or limited-quantity conditions.",
        ],
    ),

    # =========================================================================
    # 7. BEAUTY & SALON
    # =========================================================================
    IndustryType.BEAUTY_SALON: IndustryProfile(
        id=IndustryType.BEAUTY_SALON,
        display_name="Beauty / Salon",
        tone="Pampering, stylish, and empowering",
        voice="Chic, encouraging, and trendsetting",
        focus_areas=[
            "Client transformations, before-and-after reveals, and styling artistry",
            "Hair care, skincare, and nail wellness routines and expert tips",
            "Stylist and esthetician spotlights, team artistry, and salon culture",
            "Seasonal color trends, bridal glam, and self-care maintenance",
            "Appointment booking reminders, weekend specials, and salon retail products",
        ],
        recommended_hashtags=[
            "#SalonStyle",
            "#HairGoals",
            "#BeautyWellness",
            "#SelfCareDay",
            "#SalonVibes",
            "#BeforeAndAfter",
            "#HealthyHair",
        ],
        observances=[
            # January
            IndustryObservance(name="National Bubble Bath Day (Spa & Self-Care)", month=1, day=8, description="Nourishing bath soaks, body scrubs, and restorative winter spa rituals", keywords=["bubble bath", "self care", "spa day", "skin health"], priority=1),
            IndustryObservance(name="National Hat Day (Winter Hair Care)", month=1, day=15, description="Preventing winter hat hair, static flyaways, and deep conditioning hydration", keywords=["winter hair", "hair care tips", "deep conditioning", "hair hydration"], priority=2),
            IndustryObservance(name="National Compliment Day", month=1, day=24, description="Celebrating radiant confidence and empowering every client's unique beauty", keywords=["confidence", "salon love", "glow up", "beauty community"], priority=1),
            # February
            IndustryObservance(name="National Lash Day", month=2, day=19, description="Lash lifts, extensions, tinting services, and lash serum maintenance tips", keywords=["lashes", "lash lift", "extensions", "salon beauty"], priority=1),
            IndustryObservance(name="Valentine's Day Glam & Date Night Blowouts", month=2, day=14, description="Romantic date night blowouts, soft waves, bridal trials, and glam makeup", keywords=["date night hair", "blowout", "valentines glam", "salon booking"], priority=1),
            IndustryObservance(name="Random Acts of Kindness Day (Salon Pampering)", month=2, day=17, description="Complimentary scalp massage upgrades and thank-you gift bag surprises", keywords=["salon love", "scalp massage", "client appreciation", "pampering"], priority=2),
            # March
            IndustryObservance(name="International Women’s Day (Empowering Stylists)", month=3, day=8, description="Honoring our talented female stylists, master colorists, and beauty entrepreneurs", keywords=["women in beauty", "stylist spotlight", "empowerment", "salon boss"], priority=1),
            IndustryObservance(name="Spring Hair Color Trends & Highlights", month=3, day=20, description="Balayage, sun-kissed babylights, gloss toners, and seasonal hair refreshes", keywords=["balayage", "spring hair", "highlights", "color refresh"], priority=1),
            IndustryObservance(name="National Fragrance Day", month=3, day=21, description="Luxurious botanical shampoos, signature salon scents, and calming aromatherapy", keywords=["aromatherapy", "salon scent", "botanical beauty", "hair perfumes"], priority=2),
            # April
            IndustryObservance(name="World Health Day (Skin & Scalp Health)", month=4, day=7, description="Scalp detox treatments, clarifying rinses, and healthy follicular foundations", keywords=["scalp health", "skin care", "healthy scalp", "beauty wellness"], priority=1),
            IndustryObservance(name="National Hairstylist Appreciation Day", month=4, day=25, description="Honoring the creative visionaries who transform our looks and brighten our days", keywords=["hairstylist appreciation", "stylist love", "salon team", "hair artist"], priority=1),
            IndustryObservance(name="Earth Day (Clean Beauty & Sustainable Salon)", month=4, day=22, description="Cruelty-free vegan hair dyes, recyclable foil programs, and water-saving basins", keywords=["clean beauty", "sustainable salon", "cruelty free", "green beauty"], priority=1),
            # May
            IndustryObservance(name="Mother's Day Pampering Packages", month=5, day=10, floating_rule="2nd_sun_may", description="Luxury mom-and-daughter blowout packages, spa pedicures, and gift cards", keywords=["mothers day", "salon gift card", "mom pampering", "spa package"], priority=1),
            IndustryObservance(name="National Hairstyle Appreciation Day", month=5, day=30, description="Showcasing bold creative cuts, precision bobs, and textured curtain bangs", keywords=["hairstyles", "hair transformation", "precision cut", "hair inspiration"], priority=1),
            IndustryObservance(name="Summer Glow Skin Prep", month=5, day=20, description="Hydra-facials, gentle chemical peels, and glowing broad-spectrum SPF protection", keywords=["hydrafacial", "summer glow", "spf", "skincare tips"], priority=2),
            # June
            IndustryObservance(name="National Nail Polish Day", month=6, day=1, description="Summer gel color palettes, French chrome tips, and pristine cuticle care", keywords=["nail polish", "gel nails", "manicure", "nail art"], priority=1),
            IndustryObservance(name="Bridal Beauty & Wedding Season Trials", month=6, day=15, description="Bridal party hair trials, veil placement, and long-lasting airbrush makeup", keywords=["bridal hair", "wedding glam", "bridal trial", "updo"], priority=1),
            IndustryObservance(name="National Sunscreen Day (UV Hair & Skin Shield)", month=6, day=27, description="UV hair protectant sprays and color-defense leave-in conditioners for pool days", keywords=["sun protection", "uv hair spray", "color safe", "summer hair care"], priority=2),
            # July
            IndustryObservance(name="International Kissing Day (Lip Care & Plumping)", month=7, day=6, description="Sugar lip scrubs, hydrating collagen lip masks, and tinted balms", keywords=["lip care", "hydrating lips", "beauty treats", "salon skincare"], priority=2),
            IndustryObservance(name="National Hair Highlight Day", month=7, day=15, description="Caramel ribbons, cool platinum blonding, and dimensional foliage looks", keywords=["blonding", "hair highlights", "platinum blonde", "foilayage"], priority=1),
            IndustryObservance(name="National Self-Care Day", month=7, day=24, description="Booking your essential me-time: deep conditioning, blowout, and herbal tea", keywords=["self care day", "me time", "salon day", "wellness"], priority=1),
            # August
            IndustryObservance(name="National Wellness Month", month=8, day=1, is_month_long=True, description="Holistic beauty routines, mind-body relaxation, and restorative salon treatments", keywords=["wellness month", "holistic beauty", "relaxation", "spa rituals"], priority=1),
            IndustryObservance(name="National Relax Day", month=8, day=15, description="Escaping the daily hustle with quiet sensory spa rooms and hot stone pedicures", keywords=["relax day", "spa escape", "unwind", "pampering"], priority=2),
            IndustryObservance(name="Back to School Haircuts & Campus Fresh Looks", month=8, day=22, description="Freshening up layered cuts, fades, and trendy styles for students and educators", keywords=["back to school hair", "haircut", "fresh fade", "salon booking"], priority=1),
            # September
            IndustryObservance(name="National Skincare Awareness Month", month=9, day=1, is_month_long=True, description="Post-summer sun damage recovery, vitamin C serums, and barrier repair", keywords=["skincare month", "barrier repair", "vitamin c", "healthy skin"], priority=1),
            IndustryObservance(name="Fall Hair Color Shift (Rich Brunettes & Coppers)", month=9, day=20, description="Cowboy copper, glossy espresso tones, and rich auburn autumn transformations", keywords=["fall hair", "copper hair", "autumn tones", "color trends"], priority=1),
            IndustryObservance(name="World Gratitude Day (Thank You, Clients!)", month=9, day=21, description="Expressing deep gratitude to the loyal clients who make our salon thrive", keywords=["client love", "gratitude", "salon family", "client appreciation"], priority=2),
            # October
            IndustryObservance(name="National Hair Day", month=10, day=1, description="Celebrating healthy, gorgeous, and vibrant hair in all its textures and lengths", keywords=["national hair day", "hair love", "hair stylist", "good hair day"], priority=1),
            IndustryObservance(name="Breast Cancer Awareness Month (Pink Strands & Fundraisers)", month=10, day=15, is_month_long=True, description="Pink hair extensions and community salon cut-a-thons supporting cancer research", keywords=["pink hair", "breast cancer awareness", "salon fundraiser", "community"], priority=1),
            IndustryObservance(name="Halloween Glam & Creative Makeup", month=10, day=31, description="Dramatic smokey eyes, festive braids, and creative festival glam appointments", keywords=["halloween makeup", "creative beauty", "glam styling", "salon glam"], priority=2),
            # November
            IndustryObservance(name="National Entrepreneurs Day (Beauty Bosses)", month=11, day=17, floating_rule="3rd_tue_nov", description="Celebrating salon founders, suite owners, and independent master artists", keywords=["beauty boss", "salon owner", "entrepreneur", "stylist life"], priority=1),
            IndustryObservance(name="Holiday Glam Bookings Open", month=11, day=10, description="Reminder to pre-book Thanksgiving and holiday party blowouts before slots fill up", keywords=["holiday booking", "book early", "party hair", "salon schedule"], priority=1),
            IndustryObservance(name="Small Business Saturday (Salon Retail Gift Sets)", month=11, day=28, floating_rule="thanksgiving_+2", description="Professional salon shampoo duos, heat styling tools, and stocking stuffers", keywords=["shopsmall", "salon retail", "gift sets", "professional hair care"], priority=1),
            # December
            IndustryObservance(name="Holiday Party Blowout & Updo Season", month=12, day=12, description="Glamorous Hollywood waves, sleek chignons, and sparkling party hair", keywords=["holiday party hair", "updo", "hollywood waves", "glam hair"], priority=1),
            IndustryObservance(name="National Cocoa Day (Chocolate Spa Scrubs)", month=12, day=13, description="Decadent cocoa butter hand treatments and warm chocolate body wraps", keywords=["cocoa beauty", "spa day", "body scrub", "winter skin"], priority=2),
            IndustryObservance(name="New Year's Eve Glam Countdown", month=12, day=31, description="Ringing in the new year with glitter makeup, bold blowouts, and champagne vibes", keywords=["nye hair", "glam makeup", "nye blowout", "celebrate"], priority=1),
        ],
        writing_guidelines=[
            "Celebrate individual client confidence, self-care, and beauty in every form.",
            "Offer actionable, easy-to-follow styling and home maintenance advice.",
            "Foster salon community by asking followers to share their favorite looks or tag their stylist.",
        ],
    ),

    # =========================================================================
    # 8. FITNESS & HEALTHCARE
    # =========================================================================
    IndustryType.FITNESS_HEALTHCARE: IndustryProfile(
        id=IndustryType.FITNESS_HEALTHCARE,
        display_name="Fitness / Healthcare",
        tone="Motivational, supportive, and informative",
        voice="Empathetic, scientifically grounded, and encouraging",
        focus_areas=[
            "Functional movement, strength training, cardiovascular health, and mobility",
            "Preventative wellness, healthy nutrition habits, and recovery protocols",
            "Member milestones, recovery journeys, and community challenges",
            "Mental wellbeing, stress resilience, and mindful living",
            "Health awareness observances, patient education, and clinician spotlights",
        ],
        recommended_hashtags=[
            "#FitnessMotivation",
            "#WellnessJourney",
            "#HealthyLiving",
            "#MoveEveryDay",
            "#HealthAndWellness",
            "#MindBodySoul",
            "#ActiveLifestyle",
        ],
        observances=[
            # January
            IndustryObservance(name="New Year, Healthy Habits Campaign", month=1, day=1, description="Setting sustainable, joyful movement goals focused on longevity, not guilt", keywords=["new year fitness", "healthy habits", "consistency", "wellness"], priority=1),
            IndustryObservance(name="World Braille Day (Accessible Fitness)", month=1, day=4, description="Inclusive fitness programming, tactile equipment, and accessible gym facilities", keywords=["accessible fitness", "inclusive health", "fitness for all", "health equity"], priority=2),
            IndustryObservance(name="Healthy Weight Week", month=1, day=18, floating_rule="3rd_mon_jan", description="Focusing on energy, vitality, muscle retention, and metabolic nourishment", keywords=["healthy weight", "vitality", "metabolism", "body positivity"], priority=1),
            # February
            IndustryObservance(name="American Heart Month", month=2, day=1, is_month_long=True, description="Cardiovascular conditioning, blood pressure checks, and heart-healthy habits", keywords=["heart health", "cardio", "healthy heart", "blood pressure"], priority=1),
            IndustryObservance(name="National Wear Red Day", month=2, day=6, floating_rule="1st_fri_feb", description="Raising urgent awareness for women's heart disease prevention", keywords=["wear red day", "goredforwomen", "heart disease awareness", "health equity"], priority=1),
            IndustryObservance(name="World Cancer Day", month=2, day=4, description="Supporting patient recovery, oncology exercise therapy, and cancer prevention", keywords=["world cancer day", "prevention", "survivor strong", "health support"], priority=2),
            # March
            IndustryObservance(name="National Nutrition Month", month=3, day=1, is_month_long=True, description="Fueling recovery with balanced whole foods, lean proteins, and hydration", keywords=["nutrition month", "fuel your body", "clean eating", "dietitian tips"], priority=1),
            IndustryObservance(name="World Obesity Day (Inclusive Wellness)", month=3, day=4, description="Dismantling weight stigma and championing compassionate, holistic healthcare", keywords=["health equity", "wellness for all", "body positivity", "inclusive health"], priority=2),
            IndustryObservance(name="World Sleep Day", month=3, day=13, floating_rule="2nd_fri_mar", description="Why deep restorative sleep is the ultimate cornerstone of athletic recovery", keywords=["sleep health", "recovery", "restorative sleep", "sleep hygiene"], priority=1),
            # April
            IndustryObservance(name="World Health Day", month=4, day=7, description="Advocating for universal healthcare access and equitable community clinics", keywords=["world health day", "health for all", "community health", "global wellness"], priority=1),
            IndustryObservance(name="Stress Awareness Month", month=4, day=1, is_month_long=True, description="Breathwork, yoga flows, cortisol reduction, and outdoor walks to de-stress", keywords=["stress awareness", "mindfulness", "cortisol", "breathwork"], priority=1),
            IndustryObservance(name="Every Kid Healthy Week", month=4, day=20, floating_rule="4th_mon_apr", description="Encouraging youth sports, active play, and nourishing school lunches", keywords=["active kids", "youth fitness", "healthy families", "kids health"], priority=2),
            # May
            IndustryObservance(name="Mental Health Awareness Month", month=5, day=1, is_month_long=True, description="Highlighting the powerful endorphin connection between daily exercise and mental clarity", keywords=["mental health", "endorphins", "mind body connection", "exercise therapy"], priority=1),
            IndustryObservance(name="National Physical Fitness and Sports Month", month=5, day=15, is_month_long=True, description="Challenging members to hit 30 minutes of functional movement every day", keywords=["fitness month", "move daily", "strength training", "active life"], priority=1),
            IndustryObservance(name="National Senior Health & Fitness Day", month=5, day=27, floating_rule="last_wed_may", description="Low-impact mobility, joint longevity, and chair yoga for active older adults", keywords=["senior fitness", "active aging", "mobility", "joint health"], priority=1),
            # June
            IndustryObservance(name="National Running Day", month=6, day=3, floating_rule="1st_wed_jun", description="Lacing up for 5Ks, trail runs, pacing strategies, and proper footwear tips", keywords=["running day", "5k", "runner lifestyle", "cardio"], priority=1),
            IndustryObservance(name="International Day of Yoga", month=6, day=21, description="Sunrise vinyasa flows, flexibility, core stability, and centering breath", keywords=["yoga day", "vinyasa", "flexibility", "inner peace"], priority=1),
            IndustryObservance(name="Men's Health Month", month=6, day=15, is_month_long=True, description="Encouraging annual physicals, prostate checks, and proactive health screenings", keywords=["mens health", "preventative care", "screenings", "stay strong"], priority=2),
            # July
            IndustryObservance(name="UV Safety Awareness Month (Outdoor Workouts)", month=7, day=10, is_month_long=True, description="Hydration electrolytes, heat acclimatization, and sun protection on trail runs", keywords=["uv safety", "hydration", "electrolytes", "heat safety"], priority=1),
            IndustryObservance(name="World Population Day (Global Health Equity)", month=7, day=11, description="Supporting clean water access, prenatal care, and community public health", keywords=["global health", "health equity", "community clinics", "wellness"], priority=2),
            IndustryObservance(name="World Hepatitis Day", month=7, day=28, description="Liver health, routine testing, and preventative vaccinations", keywords=["liver health", "hepatitis awareness", "preventative care", "health screening"], priority=2),
            # August
            IndustryObservance(name="National Wellness Month", month=8, day=1, is_month_long=True, description="Focusing on whole-person wellbeing: physical stamina, nutrition, and rest", keywords=["wellness month", "self care", "healthy routine", "mindset"], priority=1),
            IndustryObservance(name="National Relaxation Day", month=8, day=15, description="Active recovery days: foam rolling, Epsom salt baths, and somatic stretching", keywords=["active recovery", "foam rolling", "recovery day", "mobility"], priority=2),
            IndustryObservance(name="National Breastfeeding Month", month=8, day=20, is_month_long=True, description="Postpartum fitness rehabilitation, pelvic floor therapy, and maternal wellness", keywords=["postpartum fitness", "pelvic floor", "maternal health", "new moms"], priority=2),
            # September
            IndustryObservance(name="National Yoga Month", month=9, day=1, is_month_long=True, description="Cultivating balance, spinal alignment, mindful posture, and inner focus", keywords=["yoga month", "mindful movement", "posture", "flexibility"], priority=1),
            IndustryObservance(name="World Heart Day", month=9, day=29, description="High-intensity interval training, aerobic stamina, and arterial cardiovascular health", keywords=["world heart day", "cardio workout", "healthy heart", "endurance"], priority=1),
            IndustryObservance(name="National Recovery Month", month=9, day=15, is_month_long=True, description="Celebrating addiction recovery journeys and community wellness solidarity", keywords=["recovery month", "sober life", "community support", "strength"], priority=2),
            # October
            IndustryObservance(name="World Mental Health Day", month=10, day=10, description="Creating supportive, judgment-free workout spaces that elevate mood and reduce anxiety", keywords=["mental health day", "workout for mental health", "endorphin boost", "support"], priority=1),
            IndustryObservance(name="Breast Cancer Awareness Month (Pink Ribbon Fitness)", month=10, day=15, is_month_long=True, description="Charity spin classes, breast cancer screenings, and post-surgery rehabilitation", keywords=["breast cancer awareness", "pink ribbon", "charity ride", "womens health"], priority=1),
            IndustryObservance(name="World Spine Day", month=10, day=16, description="Core stabilization exercises, ergonomic desk posture, and spine alignment", keywords=["spine health", "core strength", "posture", "ergonomics"], priority=2),
            # November
            IndustryObservance(name="Movember / Men's Mental & Physical Health", month=11, day=1, is_month_long=True, description="Growing mustaches for prostate cancer, testicular cancer, and suicide prevention", keywords=["movember", "mens mental health", "preventative health", "awareness"], priority=1),
            IndustryObservance(name="American Diabetes Month", month=11, day=10, is_month_long=True, description="How resistance training improves insulin sensitivity and steady glycemic control", keywords=["diabetes awareness", "insulin sensitivity", "strength training", "healthy blood sugar"], priority=1),
            IndustryObservance(name="Thanksgiving Turkey Trot 5K", month=11, day=26, floating_rule="thanksgiving", description="Joining the annual community morning run before gathering for holiday feasts", keywords=["turkey trot", "family run", "5k race", "gratitude"], priority=1),
            # December
            IndustryObservance(name="World AIDS Day", month=12, day=1, description="Ending HIV stigma, championing accessible care, and honoring lost heroes", keywords=["world aids day", "health equity", "compassionate care", "end hiv"], priority=1),
            IndustryObservance(name="International Day of Persons with Disabilities", month=12, day=3, description="Adaptive fitness equipment, wheelchair athletics, and neurodivergent inclusive programs", keywords=["adaptive sports", "inclusion in fitness", "disability rights", "adaptive athlete"], priority=1),
            IndustryObservance(name="Winter Fitness & Immunity Boosting", month=12, day=15, description="Vitamin D, daily hydration, sauna heat therapy, and outdoor cold immersion", keywords=["immune health", "winter fitness", "stay consistent", "healthy winter"], priority=2),
        ],
        writing_guidelines=[
            "Focus on inclusive, sustainable wellness and realistic personal progress.",
            "Include responsible wellness disclaimers (educational guidance, not individual medical advice).",
            "Encourage consistency, celebrate effort, and prioritize safety and proper form.",
        ],
    ),

    # =========================================================================
    # 9. EDUCATION & ACADEMICS
    # =========================================================================
    IndustryType.EDUCATION: IndustryProfile(
        id=IndustryType.EDUCATION,
        display_name="Education",
        tone="Inspiring, supportive, and informative",
        voice="Scholarly, encouraging, and community-oriented",
        focus_areas=[
            "Student achievements, academic breakthroughs, and graduation milestones",
            "Teacher and educator appreciation, faculty research, and innovative teaching",
            "STEM/STEAM learning, literacy campaigns, and creative arts projects",
            "Campus life, extracurricular programs, parent-teacher partnerships, and events",
            "Study tips, college prep, exam readiness, and lifelong learning resources",
        ],
        recommended_hashtags=[
            "#EducationMatters",
            "#LifelongLearning",
            "#StudentSuccess",
            "#ThankATeacher",
            "#STEMEducation",
            "#FutureLeaders",
            "#BackToSchool",
        ],
        observances=[
            # January
            IndustryObservance(name="International Day of Education", month=1, day=24, description="Celebrating education as a fundamental human right and engine of global peace", keywords=["international day of education", "education for all", "global learning", "student voice"], priority=1),
            IndustryObservance(name="National Handwriting Day", month=1, day=23, description="Cultivating penmanship, cursive writing, creative journaling, and cognitive dexterity", keywords=["handwriting", "penmanship", "creative writing", "learning skills"], priority=2),
            IndustryObservance(name="National Mentoring Month", month=1, day=15, is_month_long=True, description="The life-changing impact of educator and peer mentors guiding student ambitions", keywords=["mentorship", "guidance", "role models", "student success"], priority=1),
            # February
            IndustryObservance(name="National Inventors' Day", month=2, day=11, description="Sparking student curiosity, robotics lab prototypes, and inventive problem solving", keywords=["inventors", "robotics", "stem education", "young inventors"], priority=1),
            IndustryObservance(name="World Day of Social Justice (Equal Education)", month=2, day=20, description="Championing equitable school funding, digital device access, and literacy for all", keywords=["education equity", "digital divide", "literacy", "equal opportunity"], priority=2),
            IndustryObservance(name="Read Across America Week", month=2, day=28, floating_rule="1st_mon_mar", description="Celebrating the wonder of storytelling, school library reading marathons, and book drives", keywords=["read across america", "reading challenge", "literacy", "love of books"], priority=1),
            # March
            IndustryObservance(name="National Reading Month", month=3, day=1, is_month_long=True, description="Inspiring lifelong reading habits across all grade levels with reading bingos", keywords=["reading month", "books", "literacy", "student readers"], priority=1),
            IndustryObservance(name="Pi Day (3.14 / Math Exploration)", month=3, day=14, description="Fun math challenges, pie baking science, and celebrating mathematical wonder", keywords=["pi day", "math is fun", "stem", "math education"], priority=1),
            IndustryObservance(name="World Poetry Day", month=3, day=21, description="Student poetry slams, creative writing workshops, and expressive artistic voice", keywords=["poetry day", "creative writing", "student voice", "arts education"], priority=2),
            # April
            IndustryObservance(name="National Library Week", month=4, day=12, floating_rule="2nd_sun_apr", description="Honoring school librarians and modern multimedia learning resource hubs", keywords=["library week", "school library", "librarians", "reading resources"], priority=1),
            IndustryObservance(name="World Creativity and Innovation Day", month=4, day=21, description="Interdisciplinary STEAM projects merging arts, sciences, and engineering design", keywords=["creativity", "innovation", "steam", "project based learning"], priority=1),
            IndustryObservance(name="Earth Day (Campus Green Initiatives)", month=4, day=22, description="Student garden planting, recycling clubs, and environmental science field trips", keywords=["earth day", "campus garden", "sustainability", "eco science"], priority=2),
            # May
            IndustryObservance(name="Teacher Appreciation Week", month=5, day=5, floating_rule="1st_full_week_may", description="Heartfelt gratitude for the dedicated educators shaping minds, character, and futures", keywords=["teacher appreciation", "thank a teacher", "education heroes", "teachers rock"], priority=1),
            IndustryObservance(name="National College Signing Day", month=5, day=1, description="Celebrating graduating high school seniors as they commit to higher education and trades", keywords=["college signing day", "class of 2026", "future graduates", "higher ed"], priority=1),
            IndustryObservance(name="National Student Nurses Day", month=5, day=8, description="Honoring collegiate nursing students undergoing clinical rotations and compassionate care", keywords=["student nurses", "nursing school", "healthcare education", "future healers"], priority=2),
            # June
            IndustryObservance(name="Graduation Season & Commencement Ceremonies", month=6, day=5, description="Saluting the resilience, academic excellence, and achievements of the graduating class", keywords=["graduation", "commencement", "diploma", "graduate pride"], priority=1),
            IndustryObservance(name="World Environment Day (Eco-Education)", month=6, day=5, description="Teaching biodiversity, climate literacy, and conservation in science classrooms", keywords=["environment", "conservation", "eco education", "science class"], priority=2),
            IndustryObservance(name="Summer Reading Programs Launch", month=6, day=15, description="Preventing the summer slide with community library reading challenges and book rewards", keywords=["summer reading", "prevent summer slide", "book clubs", "kids reading"], priority=1),
            # July
            IndustryObservance(name="World Youth Skills Day", month=7, day=15, description="Vocational apprenticeships, career technical education (CTE), and future-proof skills", keywords=["youth skills", "vocational training", "cte", "career readiness"], priority=1),
            IndustryObservance(name="National Parents' Day (Family-School Partnerships)", month=7, day=26, floating_rule="4th_sun_jul", description="Strengthening family involvement, PTA initiatives, and supportive home learning environments", keywords=["parents day", "family engagement", "pta", "student support"], priority=2),
            IndustryObservance(name="Summer STEAM Camp Spotlights", month=7, day=20, description="Young coders, rocketry builds, robotics scrimmages, and scientific breakthroughs", keywords=["steam camp", "robotics", "summer learning", "coding for kids"], priority=1),
            # August
            IndustryObservance(name="Back to School Welcome & Orientation", month=8, day=15, description="Welcoming new students, campus orientations, bell schedules, and first-day excitement", keywords=["back to school", "first day of school", "campus life", "orientation"], priority=1),
            IndustryObservance(name="International Youth Day", month=8, day=12, description="Celebrating youth leadership, civic engagement, and student-driven community impact", keywords=["youth day", "student leaders", "civic engagement", "empower youth"], priority=1),
            IndustryObservance(name="National Aviation Day (Aerospace Education)", month=8, day=19, description="Inspiring flight physics, aerodynamics, rocketry, and future aerospace careers", keywords=["aviation day", "aerospace", "physics", "stem careers"], priority=2),
            # September
            IndustryObservance(name="International Literacy Day", month=9, day=8, description="Global literacy initiatives, phonics foundations, and adult literacy community programs", keywords=["literacy day", "reading matters", "phonics", "education for all"], priority=1),
            IndustryObservance(name="National Arts in Education Week", month=9, day=13, floating_rule="2nd_sun_sep", description="Advocating for music education, theater arts, visual design, and creative student expression", keywords=["arts in education", "school band", "theater arts", "creativity"], priority=1),
            IndustryObservance(name="Constitution Day (Civics & Government)", month=9, day=17, description="Hands-on civics education, mock student congress debates, and constitutional history", keywords=["constitution day", "civics education", "mock congress", "history"], priority=2),
            # October
            IndustryObservance(name="World Teachers’ Day", month=10, day=5, description="Honoring educators worldwide for their transformative dedication to the next generation", keywords=["world teachers day", "thank a teacher", "educator pride", "teaching"], priority=1),
            IndustryObservance(name="World Students’ Day", month=10, day=15, description="Celebrating student curiosity, diversity, hard work, and ambitious future dreams", keywords=["students day", "student life", "future leaders", "curiosity"], priority=1),
            IndustryObservance(name="National Checklist Day (Midterm Study Strategies)", month=10, day=30, description="Effective study guides, active recall flashcards, and balanced midterm exam preparation", keywords=["study checklist", "midterm prep", "exam tips", "study skills"], priority=2),
            # November
            IndustryObservance(name="National STEM/STEAM Day", month=11, day=8, description="Inspiring the next generation of engineers, coders, biologists, and innovators", keywords=["stem day", "steam education", "coding", "scientific inquiry"], priority=1),
            IndustryObservance(name="International Students' Day", month=11, day=17, description="Honoring international exchange students, cultural diversity, and global fellowship", keywords=["international students", "cultural exchange", "global campus", "community"], priority=2),
            IndustryObservance(name="American Education Week", month=11, day=16, floating_rule="3rd_mon_nov", description="Celebrating the full school community: teachers, counselors, bus drivers, and cafeteria staff", keywords=["american education week", "school family", "support staff", "public education"], priority=1),
            # December
            IndustryObservance(name="Computer Science Education Week / Hour of Code", month=12, day=7, floating_rule="2nd_mon_dec", description="Empowering every student to write their first line of code and demystify technology", keywords=["hour of code", "cs education", "coding in school", "technology"], priority=1),
            IndustryObservance(name="Human Rights Day (Global Citizenship Education)", month=12, day=10, description="Fostering empathy, universal human rights education, and civic responsibility", keywords=["human rights", "global citizenship", "empathy", "inclusion"], priority=2),
            IndustryObservance(name="Winter Break & Academic Reflections", month=12, day=18, description="Celebrating semester milestones, restful family winter break, and looking ahead", keywords=["winter break", "semester end", "holiday break", "rest and recharge"], priority=1),
        ],
        writing_guidelines=[
            "Protect student privacy; never share confidential student records or unconsented minor identifiers.",
            "Celebrate learning journeys, curiosity, resilience, and collaborative discovery.",
            "Keep explanations engaging, accessible, and positive for students and parents alike.",
        ],
    ),
}


def get_industry_profile(industry: IndustryType | str) -> IndustryProfile:
    """Retrieve the deterministic industry profile for a given industry.

    Raises:
        ValueError: If the industry cannot be recognized.
    """
    if isinstance(industry, str):
        industry_enum = IndustryType.from_str(industry)
    else:
        industry_enum = industry

    profile = INDUSTRY_PROFILES.get(industry_enum)
    if not profile:
        raise ValueError(f"No profile configured for industry: {industry_enum}")
    return profile


def list_supported_industries() -> list[IndustryProfile]:
    """Return all supported industry profiles."""
    return list(INDUSTRY_PROFILES.values())
