#!/usr/bin/env python3
"""Generate roster_100.json with exactly 100 unique, authentic Kerala characters
grouped into 13 exact categories and 10 batches of 10."""

import json
import os

# 12 realistic Kerala / South Indian skin tones
SKIN_TONES = [
    '#9d6442', '#a86e49', '#b27750', '#bc8159', '#c58c64', '#945c3b',
    '#8b5435', '#ad724c', '#b77d56', '#c1865f', '#a16845', '#ca936c',
]

CHARACTERS = [
    # =========================================================================
    # BATCH 1: elders (10) -> krl_001 .. krl_010
    # =========================================================================
    ('krl_001', 'Chacko Varghese', 'ചാക്കോ വർഗ്ഗീസ്', 'elders', 'm', 71, 'Retired Village Elder', 'kasavu_mundu', '#f5f0e3', '#f5efe1', 'kasavu', ['glasses', 'cane', 'thorthu'], 'elder_wrinkles', '#c9c7c4', 'rpm_male_street.glb', 1.72, 'elder', 'elder', ['രാവിലെ നല്ല ചൂട് ചായ കിട്ടിയോ?', 'പണ്ടത്തെ കൊച്ചി പോലല്ല ഇന്ന്!']),
    ('krl_002', 'Meenakshi Amma', 'മീനാക്ഷി അമ്മ', 'elders', 'f', 68, 'Senior Homemaker', 'kasavu_saree', '#21593c', '#f5efe0', 'kasavu', ['glasses', 'mullappoo'], 'pottu', '#b7b5b2', 'rpm_female_aurora.glb', 1.56, 'elder', 'elder', ['സുഖമാണോ മോനേ?', 'അമ്പലത്തിൽ തൊഴുതിട്ട് വരാം.']),
    ('krl_003', 'Gopalan Nair', 'ഗോപാലൻ നായർ', 'elders', 'm', 74, 'Retired Postman', 'mundu', '#d9e3ec', '#f3efe4', 'stripes', ['glasses', 'cane', 'watch'], 'mustache', '#d4d2ce', 'rpm_male_preview.glb', 1.69, 'slim', 'elder', ['കത്ത് കൊണ്ടുവന്ന കാലമൊക്കെ പോയി.', 'സൂക്ഷിച്ച് വണ്ടി ഓടിക്കൂ.']),
    ('krl_004', 'Kunjamma Mathew', 'കുഞ്ഞമ്മ മാത്യു', 'elders', 'f', 66, 'Retired Nurse', 'cotton_saree', '#e2d8f0', '#dfd2ec', 'floral_border', ['glasses'], 'clean', '#9c9a97', 'rpm_female_brunette.glb', 1.58, 'elder', 'elder', ['മഴ വരുന്നതിനു മുൻപ് വീട്ടിൽ പോകാം.', 'ആരോഗ്യം ശ്രദ്ധിക്കണം കേട്ടോ.']),
    ('krl_005', 'Hameed Haji', 'ഹമീദ് ഹാജി', 'elders', 'm', 69, 'Retired Timber Merchant', 'mundu', '#f1f3f5', '#f3eee2', 'solid', ['glasses', 'watch', 'thorthu'], 'beard', '#c2c0bc', 'rpm_male_street.glb', 1.73, 'broad', 'elder', ['നല്ല കച്ചവടം നടക്കട്ടെ!', 'ചായക്കടയിൽ ഒന്ന് ഇരിക്കാം.']),
    ('krl_006', 'Sarada Teacher', 'ശാരദ ടീച്ചർ', 'elders', 'f', 67, 'Retired Schoolmistress', 'kasavu_saree', '#6b1d28', '#f6f0e2', 'kasavu', ['glasses', 'book'], 'pottu', '#a7a4a1', 'rpm_female_brunette.glb', 1.57, 'average', 'elder', ['നന്നായി പഠിക്കണം, കേട്ടല്ലോ?', 'കുട്ടികളെയൊക്കെ കാണാൻ സന്തോഷം.']),
    ('krl_007', 'Damodaran Achari', 'ദാമോദരൻ ആചാരി', 'elders', 'm', 72, 'Master Carpenter', 'mundu', '#dfd6c2', '#eae4d4', 'solid', ['thorthu', 'cane'], 'elder_wrinkles', '#bcbab7', 'rpm_male_preview.glb', 1.66, 'slim', 'elder', ['തേക്ക് മരത്തിന് നല്ല ഉറപ്പാണ്.', 'പണി തീരാറായി.']),
    ('krl_008', 'Fathima Umma', 'ഫാത്തിമ ഉമ്മ', 'elders', 'f', 70, 'Elder Matriarch', 'cotton_saree', '#275966', '#214d58', 'floral_border', ['glasses'], 'clean', '#b0aeab', 'rpm_female_brunette.glb', 1.55, 'elder', 'elder', ['ഭക്ഷണം കഴിച്ചോ മക്കളേ?', 'വെയിലിൽ അധികം നടക്കണ്ട.']),
    ('krl_009', 'Vasudevan Menon', 'വാസുദേവൻ മേനോൻ', 'elders', 'm', 75, 'Retired Bank Manager', 'kurta_mundu', '#f0e7d0', '#f4efe0', 'kasavu', ['glasses', 'cane', 'watch'], 'mustache', '#d9d7d4', 'rpm_male_street.glb', 1.71, 'elder', 'elder', ['പത്രം വായിച്ചോ ഇന്ന്?', 'വൈകിട്ട് നടക്കാൻ പോകണം.']),
    ('krl_010', 'Rosamma Thomas', 'റോസമ്മ തോമസ്', 'elders', 'f', 65, 'Garden Homemaker', 'cotton_saree', '#c46c54', '#eee6d6', 'floral_border', ['glasses'], 'clean', '#8b8885', 'rpm_female_aurora.glb', 1.59, 'average', 'elder', ['പൂന്തോട്ടത്തിൽ നല്ല മഴ കിട്ടി.', 'ചായ കുടിച്ചിട്ട് പോകാം.']),

    # =========================================================================
    # BATCH 2: youth (10 of 15) -> krl_011 .. krl_020
    # =========================================================================
    ('krl_011', 'Nikhil Raj', 'നിഖിൽ രാജ്', 'youth', 'm', 24, 'Kochi Street Rider', 'streetwear', '#b9262a', '#1b1c20', 'solid', ['sunglasses', 'watch'], 'stubble', '#141212', 'rpm_male_street.glb', 1.80, 'youth', 'youth', ['റൈഡിന് ഇറങ്ങുന്നോ?', 'ഇന്ന് ബ്രോഡ്‌വേയിൽ തിരക്കാണ്.']),
    ('krl_012', 'Ananya Nair', 'അനന്യ നായർ', 'youth', 'f', 22, 'Graphic Designer', 'churidar', '#d84f48', '#f2e8d4', 'floral_border', ['watch'], 'pottu', '#171413', 'rpm_female_aurora.glb', 1.63, 'youth', 'youth', ['കഫേയിൽ വെച്ച് കാണാം!', 'മഴ നനയാതെ വരൂ.']),
    ('krl_013', 'Ameer Salman', 'അമീർ സൽമാൻ', 'youth', 'm', 25, 'Freelance Photographer', 'casual_shirt_trousers', '#2f4d3b', '#26292e', 'solid', ['sunglasses', 'watch', 'backpack'], 'beard', '#121010', 'rpm_male_preview.glb', 1.78, 'average', 'youth', ['ഫോർട്ട് കൊച്ചിയിൽ നല്ല ലൈറ്റാ!', 'ഒരു ഷോട്ട് എടുക്കട്ടെ?']),
    ('krl_014', 'Divya Krishnan', 'ദിവ്യ കൃഷ്ണൻ', 'youth', 'f', 23, 'Boutique Stylist', 'kasavu_saree', '#8c1e34', '#f6f0e2', 'kasavu', ['mullappoo', 'watch'], 'pottu', '#131010', 'rpm_female_aurora.glb', 1.64, 'slim', 'youth', ['ഓണം കളക്ഷൻ എത്തിയിട്ടുണ്ട്!', 'സെറ്റ് മുണ്ട് സൂപ്പർ അല്ലേ?']),
    ('krl_015', 'Jithu Sebastian', 'ജിത്തു സെബാസ്റ്റ്യൻ', 'youth', 'm', 22, 'Local Footballer', 'streetwear', '#c92127', '#f0eadb', 'jersey', ['watch'], 'stubble', '#151212', 'rpm_male_street.glb', 1.81, 'youth', 'youth', ['വൈകിട്ട് സെവൻസ് കളിക്കാൻ വാ!', 'ഇന്ന് നമ്മൾ ജയിക്കും!']),
    ('krl_016', 'Neha Varma', 'നേഹ വർമ്മ', 'youth', 'f', 24, 'Cafe Barista', 'churidar', '#28646e', '#202428', 'solid', ['watch'], 'clean', '#1b1512', 'rpm_female_aurora.glb', 1.65, 'slim', 'youth', ['ഐസ്ഡ് കോഫി വേണോ?', 'മ്യൂസിക് അടിപൊളിയാ!']),
    ('krl_017', 'Rohith Menon', 'രോഹിത് മേനോൻ', 'youth', 'm', 26, 'Bike Mechanic', 'casual_shirt_trousers', '#222830', '#3d4550', 'checks', ['watch'], 'beard', '#121110', 'rpm_male_preview.glb', 1.76, 'broad', 'youth', ['എൻജിൻ സൗണ്ട് കേട്ടാൽ അറിയാം.', 'ടയർ പ്രഷർ നോക്കാം.']),
    ('krl_018', 'Aishwarya Pillai', 'ഐശ്വര്യ പിള്ള', 'youth', 'f', 21, 'Content Creator', 'streetwear', '#e07a5f', '#22252b', 'solid', ['sunglasses', 'headphones'], 'clean', '#181414', 'rpm_female_brunette.glb', 1.62, 'youth', 'youth', ['റീൽ എടുക്കാൻ നല്ല സ്ഥലമാ!', 'കൊച്ചി വൈബ് വേറെ ലെവലാ.']),
    ('krl_019', 'Vishnu Prasad', 'വിഷ്ണു പ്രസാദ്', 'youth', 'm', 23, 'Delivery Partner', 'casual_shirt_trousers', '#d9761c', '#1e2126', 'solid', ['backpack', 'watch'], 'stubble', '#151312', 'rpm_male_preview.glb', 1.74, 'average', 'youth', ['ഓർഡർ ലേറ്റാവാതെ എത്തിക്കണം!', 'ട്രാഫിക് ബ്ലോക്ക് ഉണ്ട്.']),
    ('krl_020', 'Mariyam Sulfikar', 'മറിയം സുൽഫിക്കർ', 'youth', 'f', 24, 'Architect Intern', 'churidar', '#b89448', '#f2ebdc', 'stripes', ['glasses', 'backpack'], 'clean', '#141110', 'rpm_female_aurora.glb', 1.64, 'slim', 'youth', ['ലേറ്ററൈറ്റ് ഭിത്തികൾ സൂപ്പർ ആകും.', 'സൈറ്റ് വിസിറ്റിന് പോകുവാ.']),

    # =========================================================================
    # BATCH 3: youth (5: 021..025) + students (5: 026..030)
    # =========================================================================
    ('krl_021', 'Akshay Babu', 'അക്ഷയ് ബാബു', 'youth', 'm', 25, 'Gym Trainer', 'streetwear', '#1f2328', '#33363b', 'solid', ['sunglasses', 'watch'], 'beard', '#121010', 'rpm_male_street.glb', 1.83, 'broad', 'youth', ['വർക്ക്‌ഔട്ട് മിസ്സാക്കല്ലേ!', 'ഡയറ്റ് ഫോളോ ചെയ്യണം.']),
    ('krl_022', 'Sneha George', 'സ്നേഹ ജോർജ്', 'youth', 'f', 22, 'Dance Choreographer', 'churidar', '#9e2e5c', '#f5e8dc', 'floral_border', ['watch'], 'clean', '#181414', 'rpm_female_celeste.glb', 1.61, 'youth', 'youth', ['സ്റ്റെപ്പ് ഒന്നുകൂടി പ്രാക്ടീസ് ചെയ്യാം!', 'കലോത്സവം വരുന്നുണ്ടല്ലോ.']),
    ('krl_023', 'Farhan Niyas', 'ഫർഹാൻ നിയാസ്', 'youth', 'm', 24, 'DJ & Event Host', 'streetwear', '#1c3b57', '#1d1f23', 'stripes', ['sunglasses', 'headphones', 'watch'], 'stubble', '#111010', 'rpm_male_preview.glb', 1.79, 'average', 'youth', ['സൗണ്ട് ചെക്ക് റെഡിയാണോ?', 'രാത്രി പരിപാടി പൊളിക്കും!']),
    ('krl_024', 'Reshma Suresh', 'രേഷ്മ സുരേഷ്', 'youth', 'f', 25, 'Travel Vlogger', 'streetwear', '#3a7563', '#2d3238', 'solid', ['backpack', 'sunglasses'], 'clean', '#161212', 'rpm_female_celeste.glb', 1.66, 'youth', 'youth', ['മൂന്നാറിലേക്ക് റോഡ് ട്രിപ്പ് പോകാം!', 'ഹൗസ് ബോട്ട് ബുക്ക് ചെയ്തു.']),
    ('krl_025', 'Aravind Sankar', 'അരവിന്ദ് ശങ്കർ', 'youth', 'm', 23, 'Music Guitarist', 'casual_shirt_trousers', '#dfd3bb', '#31373d', 'solid', ['headphones', 'watch'], 'beard', '#161313', 'rpm_male_preview.glb', 1.77, 'slim', 'youth', ['പുതിയ പാട്ട് കമ്പോസ് ചെയ്യുവാ.', 'ഈവനിംഗ് ജാമിംഗിന് വാ.']),

    ('krl_026', 'Akhil Mohan', 'അഖിൽ മോഹൻ', 'students', 'm', 20, 'Engineering Student', 'casual_shirt_trousers', '#dfd6c2', '#3f4938', 'stripes', ['backpack', 'headphones', 'watch'], 'stubble', '#141212', 'rpm_male_preview.glb', 1.77, 'youth', 'student', ['കോളേജിൽ ലേറ്റായി!', 'ചായ കുടിച്ചിട്ട് ലാബിൽ പോകാം.']),
    ('krl_027', 'Devika Menon', 'ദേവിക മേനോൻ', 'students', 'f', 19, 'Literature Student', 'churidar', '#e8d7bd', '#d9cbb3', 'floral_border', ['backpack', 'book'], 'pottu', '#151212', 'rpm_female_aurora.glb', 1.60, 'slim', 'student', ['നോട്ട്സ് കോപ്പി എടുക്കാൻ പോകാം!', 'ലൈബ്രറിയിൽ കാണാം.']),
    ('krl_028', 'Midhun Das', 'മിഥുൻ ദാസ്', 'students', 'm', 21, 'Computer Science Student', 'streetwear', '#2b476e', '#202328', 'solid', ['backpack', 'glasses', 'lanyard'], 'clean', '#171312', 'rpm_male_preview.glb', 1.75, 'slim', 'student', ['പ്രോജക്റ്റ് സബ്മിഷൻ നാളെയാ!', 'കാന്റീനിൽ പഴംപൊരി തീർന്നിട്ടില്ല.']),
    ('krl_029', 'Hanna Mariam', 'ഹന്നാ മറിയം', 'students', 'f', 20, 'Medical Student', 'churidar', '#5b8ba0', '#eef0f2', 'solid', ['backpack', 'glasses', 'book', 'lanyard'], 'clean', '#161212', 'rpm_female_brunette.glb', 1.62, 'slim', 'student', ['ക്ലിനിക്കൽ പോസ്റ്റിംഗിന് പോകണം.', 'ഇന്ന് വായ്വ ഉണ്ട്!']),
    ('krl_030', 'Basil Joy', 'ബേസിൽ ജോയ്', 'students', 'm', 19, 'Arts College Student', 'casual_shirt_trousers', '#82392f', '#28303b', 'checks', ['backpack', 'headphones'], 'clean', '#141212', 'rpm_male_preview.glb', 1.76, 'youth', 'student', ['ഫെസ്റ്റ് പ്രാക്ടീസിന് ആൾക്കാർ കുറവാ!', 'ബസ് ഇപ്പോൾ വരും.']),

    # =========================================================================
    # BATCH 4: students (5: 031..035) + shopkeepers (5: 036..040)
    # =========================================================================
    ('krl_031', 'Malavika Nair', 'മാളവിക നായർ', 'students', 'f', 20, 'Commerce Student', 'churidar', '#c95c68', '#f4ebd9', 'solid', ['backpack', 'watch'], 'pottu', '#151212', 'rpm_female_celeste.glb', 1.61, 'youth', 'student', ['സെമിനാർ സ്ലൈഡ്സ് തയ്യാറായി.', 'ഹോസ്റ്റൽ ബസ് പോയോ?']),
    ('krl_032', 'Adithya Kumar', 'ആദിത്യ കുമാർ', 'students', 'm', 21, 'Marine Engg Cadet', 'school_uniform', '#f2f4f7', '#1d2738', 'solid', ['lanyard', 'backpack', 'watch'], 'clean', '#131111', 'rpm_male_preview.glb', 1.79, 'average', 'student', ['പോർട്ട് ട്രെയിനിംഗ് ഉണ്ട് ഇന്ന്.', 'യൂണിഫോം അയേൺ ചെയ്തു.']),
    ('krl_033', 'Shilpa Vincent', 'ശിൽപ്പ വിൻസെന്റ്', 'students', 'f', 19, 'Fine Arts Student', 'streetwear', '#c98d28', '#2a3441', 'solid', ['backpack', 'book'], 'clean', '#181414', 'rpm_female_brunette.glb', 1.59, 'slim', 'student', ['സ്കെച്ച് ബുക്ക് മറന്നിട്ടില്ല.', 'ഫോർട്ട് കൊച്ചി വരയ്ക്കാം.']),
    ('krl_034', 'Rijas Muhammed', 'റിജാസ് മുഹമ്മദ്', 'students', 'm', 20, 'Polytechnic Student', 'casual_shirt_trousers', '#346158', '#27292e', 'solid', ['backpack', 'headphones'], 'stubble', '#121010', 'rpm_male_preview.glb', 1.74, 'youth', 'student', ['വർക്ക്‌ഷോപ്പ് ക്ലാസ്സ് കഴിഞ്ഞു.', 'ജൂസ് കടയിൽ കേറാം.']),
    ('krl_035', 'Keerthi Suresh', 'കീർത്തി സുരേഷ്', 'students', 'f', 21, 'Law Student', 'churidar', '#2d3b54', '#eef0f2', 'solid', ['backpack', 'glasses', 'book'], 'pottu', '#151212', 'rpm_female_aurora.glb', 1.63, 'average', 'student', ['മൂട്ട് കോർട്ട് നാളെയാ!', 'വായിക്കാൻ ഒരുപാടുണ്ട്.']),

    ('krl_036', 'Kannan Chettan', 'കണ്ണൻ ചേട്ടൻ', 'shopkeepers', 'm', 46, 'Local Tea Shop Owner', 'lungi', '#4a4e54', '#8f3f36', 'checks', ['thorthu', 'watch'], 'beard', '#191616', 'rpm_male_street.glb', 1.71, 'broad', 'shopkeeper', ['ചൂട് ചായയും പഴംപൊരിയും റെഡി!', 'എന്താ വേണ്ടേ മോനേ?']),
    ('krl_037', 'Leela Amma', 'ലീല അമ്മ', 'shopkeepers', 'f', 51, 'Spice & Grocery Owner', 'cotton_saree', '#a64d27', '#e8d7bd', 'floral_border', ['glasses'], 'pottu', '#231f1e', 'rpm_female_aurora.glb', 1.58, 'average', 'shopkeeper', ['നല്ല കുരുമുളകും ഏലക്കായും ഉണ്ട്.', 'ബാക്കി പൈസ ഇതാ.']),
    ('krl_038', 'Rafi Bakery', 'റാഫി', 'shopkeepers', 'm', 39, 'Bakery Owner', 'casual_shirt_trousers', '#d4e2ea', '#2b323b', 'solid', ['watch'], 'mustache', '#181515', 'rpm_male_preview.glb', 1.73, 'average', 'shopkeeper', ['ഫ്രഷ് പഫ്‌സും കട്ട്‌ലറ്റും ഉണ്ട്!', 'പാക്കിങ് ഇപ്പൊ ശരിയാക്കാം.']),
    ('krl_039', 'Soman Textiles', 'സോമൻ നായർ', 'shopkeepers', 'm', 54, 'Textile Shop Owner', 'mundu', '#ede6d4', '#f4efe2', 'solid', ['glasses', 'watch'], 'mustache', '#42403f', 'rpm_male_street.glb', 1.70, 'broad', 'shopkeeper', ['കസവ് സാരി ഇവിടെ നോക്കൂ!', 'വില കുറച്ച് തരാം.']),
    ('krl_040', 'Deepa Pharmacist', 'ദീപ രാജ്', 'shopkeepers', 'f', 37, 'Pharmacy Owner', 'churidar', '#287a6b', '#eef3f2', 'solid', ['glasses', 'lanyard'], 'pottu', '#181414', 'rpm_female_brunette.glb', 1.61, 'average', 'shopkeeper', ['കുറിപ്പടി കാണിക്കൂ.', 'രാവിലെയും രാത്രിയും കഴിക്കണം.']),

    # =========================================================================
    # BATCH 5: shopkeepers (3: 041..043) + drivers (7: 044..050)
    # =========================================================================
    ('krl_041', 'Varghese Hardware', 'വർഗ്ഗീസ് പോൾ', 'shopkeepers', 'm', 49, 'Hardware Store Owner', 'casual_shirt_trousers', '#886e4c', '#3c4045', 'checks', ['watch'], 'mustache', '#2b2827', 'rpm_male_preview.glb', 1.74, 'broad', 'shopkeeper', ['പെയിന്റും ബ്രഷും ഇവിടെയുണ്ട്.', 'ബിൽ എഴുതിത്തരാം.']),
    ('krl_042', 'Amina Fruit Stall', 'ആമിന ബീവി', 'shopkeepers', 'f', 44, 'Fruit Vendor', 'cotton_saree', '#2f6d52', '#35785b', 'floral_border', [], 'clean', '#201c1c', 'rpm_female_aurora.glb', 1.59, 'average', 'shopkeeper', ['നല്ല നേന്ത്രപ്പഴം ഉണ്ട്!', 'ഒരു കിലോ ആക്കട്ടെ?']),
    ('krl_043', 'Suresh Electronics', 'സുരേഷ് കുമാർ', 'shopkeepers', 'm', 36, 'Mobile Repair Shop', 'casual_shirt_trousers', '#344c63', '#23262b', 'solid', ['glasses', 'watch'], 'stubble', '#151313', 'rpm_male_preview.glb', 1.75, 'slim', 'shopkeeper', ['ഡിസ്പ്ലേ അര മണിക്കൂറിൽ ശരിയാക്കാം.', 'ചാർജർ ചെക്ക് ചെയ്യാം.']),

    ('krl_044', 'Sajeev Auto', 'സജീവ് കുമാർ', 'drivers', 'm', 43, 'Auto-Rickshaw Driver', 'khaki_uniform', '#a89062', '#7e6a46', 'khaki', ['thorthu', 'watch'], 'mustache', '#1e1b1a', 'rpm_male_preview.glb', 1.72, 'average', 'driver', ['എങ്ങോട്ടാ ചേട്ടാ പോകേണ്ടത്?', 'മീറ്റർ ഇട്ടോളാം, കയറൂ!']),
    ('krl_045', 'Shaji KSRTC', 'ഷാജി വർഗ്ഗീസ്', 'drivers', 'm', 47, 'KSRTC Bus Driver', 'khaki_uniform', '#9e8659', '#6e5c3d', 'khaki', ['watch', 'sunglasses'], 'mustache', '#272423', 'rpm_male_preview.glb', 1.76, 'broad', 'driver', ['അടുത്ത സ്റ്റോപ്പ് വൈറ്റില!', 'മുന്നോട്ട് കേറി നിൽക്കൂ.']),
    ('krl_046', 'Noushad Auto', 'നൗഷാദ്', 'drivers', 'm', 38, 'Auto-Rickshaw Driver', 'khaki_uniform', '#b09665', '#7e6945', 'khaki', ['thorthu'], 'beard', '#151312', 'rpm_male_preview.glb', 1.70, 'slim', 'driver', ['ഷോർട്ട് കട്ട് പിടിക്കാം!', 'റെയിൽവേ സ്റ്റേഷനിലേക്ക് അഞ്ചു മിനിറ്റ്.']),
    ('krl_047', 'Manoj Taxi', 'മനോജ് പിള്ള', 'drivers', 'm', 41, 'Tourist Taxi Driver', 'casual_shirt_trousers', '#eef1f5', '#29303b', 'solid', ['sunglasses', 'watch'], 'stubble', '#181515', 'rpm_male_preview.glb', 1.75, 'average', 'driver', ['എയർപോർട്ട് പിക്കപ്പ് ഉണ്ടോ?', 'മൂന്നാർ യാത്രയ്ക്ക് വണ്ടി റെഡി.']),
    ('krl_048', 'Sudheer Bus Cond', 'സുധീർ ബാബു', 'drivers', 'm', 35, 'Bus Conductor', 'khaki_uniform', '#a48d5e', '#756342', 'khaki', ['lanyard', 'watch'], 'mustache', '#161414', 'rpm_male_preview.glb', 1.71, 'slim', 'driver', ['ടിക്കറ്റ്, ടിക്കറ്റ്!', 'ബാക്കി പൈസ ഇറങ്ങുമ്പോൾ വാങ്ങൂ.']),
    ('krl_049', 'Binu Auto', 'ബിനു മാത്യു', 'drivers', 'm', 45, 'Night Auto Driver', 'khaki_uniform', '#998258', '#6a593b', 'khaki', ['thorthu', 'glasses'], 'beard', '#2d2a29', 'rpm_male_preview.glb', 1.69, 'average', 'driver', ['രാത്രി സവാരി റെഡി!', 'പേടി വേണ്ട, വീട്ടിൽ എത്തിക്കാം.']),
    ('krl_050', 'Pradeep Cab', 'പ്രദീപ് നായർ', 'drivers', 'm', 33, 'App Cab Driver', 'casual_shirt_trousers', '#2b3e52', '#1f2328', 'solid', ['watch', 'sunglasses'], 'stubble', '#151212', 'rpm_male_preview.glb', 1.77, 'average', 'driver', ['ലൊക്കേഷൻ ഷെയർ ചെയ്തോ?', 'എ.സി ഓൺ ചെയ്തിട്ടുണ്ട്.']),

    # =========================================================================
    # BATCH 6: drivers (1: 051) + fishermen (8: 052..059) + farmers (1: 060)
    # =========================================================================
    ('krl_051', 'Radha Auto', 'രാധാകൃഷ്ണൻ', 'drivers', 'm', 50, 'Truck Driver', 'casual_shirt_trousers', '#6e8291', '#38414a', 'checks', ['thorthu', 'watch'], 'mustache', '#3d3a39', 'rpm_male_preview.glb', 1.73, 'broad', 'driver', ['കോഴിക്കോട് ലോഡ് ഇറക്കണം.', 'രാത്രി വണ്ടി ഓടിക്കുമ്പോൾ സൂക്ഷിക്കണം.']),

    ('krl_052', 'Raghavan Coastal', 'രാഘവൻ', 'fishermen', 'm', 48, 'Senior Fisherman', 'lungi', '#4a5258', '#2a4d69', 'checks', ['headwrap', 'thorthu'], 'beard', '#2c2928', 'rpm_male_street.glb', 1.71, 'broad', 'fisherman', ['ഇന്ന് നല്ല ചാള കിട്ടി!', 'കടലിൽ കാറ്റ് ശക്തമാണ്.']),
    ('krl_053', 'Antony Boatman', 'ആന്റണി', 'fishermen', 'm', 42, 'Fishing Boat Captain', 'lungi', '#356078', '#8a3e32', 'checks', ['headwrap'], 'mustache', '#1a1717', 'rpm_male_preview.glb', 1.75, 'broad', 'fisherman', ['വല ഇറക്കാൻ സമയമായി.', 'ചീനവല കയറ്റൂ!']),
    ('krl_054', 'Vijayan Fish', 'വിജയൻ', 'fishermen', 'm', 36, 'Harbour Worker', 'lungi', '#2f3d47', '#35614c', 'checks', ['thorthu'], 'stubble', '#151313', 'rpm_male_street.glb', 1.73, 'average', 'fisherman', ['അയിലയും കരിമീനും ഫ്രഷ് ആ!', 'ഐസ് ബോക്സ് ഇങ്ങെടുക്ക്.']),
    ('krl_055', 'Marykkutty', 'മേരിക്കുട്ടി', 'fishermen', 'f', 46, 'Coastal Fish Vendor', 'cotton_saree', '#2d5c73', '#234a5e', 'floral_border', [], 'clean', '#201c1c', 'rpm_female_brunette.glb', 1.58, 'average', 'fisherman', ['കരിമീൻ വേണോ ചേച്ചീ?', 'രാവിലെ പിടിച്ച മീനാ!']),
    ('krl_056', 'Xavier Netter', 'സേവ്യർ', 'fishermen', 'm', 53, 'Net Mender', 'lungi', '#786855', '#523428', 'checks', ['headwrap', 'thorthu'], 'beard', '#4a4745', 'rpm_male_preview.glb', 1.68, 'slim', 'fisherman', ['വല തുന്നാൻ കുറച്ച് സമയമെടുക്കും.', 'മഴയ്ക്ക് മുന്നേ തീർക്കണം.']),
    ('krl_057', 'Sali Backwater', 'സാലി', 'fishermen', 'm', 34, 'Backwater Oarsman', 'lungi', '#8f3a2e', '#2d4e5e', 'stripes', ['thorthu'], 'stubble', '#141212', 'rpm_male_street.glb', 1.74, 'average', 'fisherman', ['വള്ളത്തിൽ കയറൂ, കായൽ കാണാം!', 'ആലപ്പുഴ കായൽ ഭംഗിയല്ലേ?']),
    ('krl_058', 'Thresiamma', 'ത്രേസ്യാമ്മ', 'fishermen', 'f', 50, 'Dried Fish Seller', 'cotton_saree', '#8f523a', '#e8d8c2', 'floral_border', [], 'clean', '#383433', 'rpm_female_brunette.glb', 1.56, 'average', 'fisherman', ['നല്ല ഉണക്കമീൻ ഉണ്ട്!', 'വില പേശണ്ട, നല്ല സാധനമാ.']),
    ('krl_059', 'Joseph Pier', 'ജോസഫ്', 'fishermen', 'm', 40, 'Pier Deckhand', 'lungi', '#4a5d47', '#354961', 'checks', ['headwrap', 'watch'], 'mustache', '#1b1918', 'rpm_male_street.glb', 1.76, 'broad', 'fisherman', ['കയർ മുറുക്കി കെട്ടൂ!', 'വള്ളം അടുത്തു.']),

    ('krl_060', 'Sankaran Farmer', 'ശങ്കരൻ', 'farmers', 'm', 55, 'Paddy Farmer', 'mundu', '#dfd6c2', '#efe9da', 'solid', ['headwrap', 'thorthu'], 'mustache', '#4f4c49', 'rpm_male_street.glb', 1.68, 'average', 'farmer', ['ഈ തവണ നല്ല കൊയ്ത്താ!', 'പാടത്ത് വെള്ളം കയറാതെ നോക്കണം.']),

    # =========================================================================
    # BATCH 7: farmers (7: 061..067) + professionals (3: 068..070)
    # =========================================================================
    ('krl_061', 'Narayani Amma', 'നാരായണി അമ്മ', 'farmers', 'f', 52, 'Agricultural Worker', 'cotton_saree', '#5d7a3e', '#d6c8ad', 'floral_border', ['headwrap'], 'pottu', '#33302e', 'rpm_female_aurora.glb', 1.55, 'slim', 'farmer', ['ഞാറു നടാൻ സമയമായി!', 'മഴ നനഞ്ഞ് പണിയെടുക്കാം.']),
    ('krl_062', 'Kuttappan', 'കുട്ടപ്പൻ', 'farmers', 'm', 49, 'Coconut Climber', 'lungi', '#635341', '#42593b', 'checks', ['thorthu', 'headwrap'], 'mustache', '#282524', 'rpm_male_preview.glb', 1.69, 'broad', 'farmer', ['തേങ്ങ ഇടാൻ കയറുവാ!', 'മാറി നിൽക്കണേ താഴെ.']),
    ('krl_063', 'Mathew Rubber', 'മാത്യു വർഗ്ഗീസ്', 'farmers', 'm', 47, 'Rubber Tapper', 'lungi', '#4a5449', '#6e342d', 'checks', ['thorthu'], 'beard', '#262322', 'rpm_male_street.glb', 1.72, 'average', 'farmer', ['വെളുപ്പിന് ടാപ്പിംഗ് കഴിഞ്ഞു.', 'പാൽ ഷീറ്റാക്കാൻ വയ്ക്കുവാ.']),
    ('krl_064', 'Parvathi Devi', 'പാർവതി ദേവി', 'farmers', 'f', 44, 'Tea Estate Worker', 'cotton_saree', '#3a6646', '#e3d5bc', 'floral_border', ['headwrap', 'thorthu'], 'pottu', '#1f1c1c', 'rpm_female_aurora.glb', 1.57, 'slim', 'farmer', ['മൂന്നാർ തേയില നല്ല വാസനയാ!', 'കൊളുന്ത് നുള്ളാൻ പോകുവാ.']),
    ('krl_065', 'Balan Spice', 'ബാലൻ', 'farmers', 'm', 58, 'Spice Grower', 'mundu', '#b8ab8e', '#ece6d6', 'solid', ['glasses', 'thorthu'], 'elder_wrinkles', '#666360', 'rpm_male_preview.glb', 1.70, 'average', 'farmer', ['ഇടുക്കി ഏലക്കായയ്ക്ക് ഡിമാൻഡ് ഉണ്ട്.', 'ജൈവ വളമാണ് നല്ലത്.']),
    ('krl_066', 'Shobhana', 'ശോഭന', 'farmers', 'f', 42, 'Vegetable Grower', 'cotton_saree', '#8f3f52', '#e8d8c2', 'floral_border', [], 'pottu', '#1c1818', 'rpm_female_brunette.glb', 1.58, 'average', 'farmer', ['നാടൻ ചീരയും വഴുതനങ്ങയും ഉണ്ട്.', 'തോട്ടത്തിൽ നിന്ന് നേരെ കൊണ്ടുവന്നതാ.']),
    ('krl_067', 'Ibrahim Banana', 'ഇബ്രാഹിം', 'farmers', 'm', 45, 'Banana Planter', 'lungi', '#d4d8dc', '#2c4f69', 'checks', ['thorthu'], 'beard', '#22201f', 'rpm_male_street.glb', 1.74, 'broad', 'farmer', ['നേന്ത്രക്കുലയ്ക്ക് നല്ല തൂക്കമുണ്ട്!', 'ഓണത്തിനാ കച്ചവടം.']),

    ('krl_068', 'Arjun Nair IT', 'അർജുൻ നായർ', 'professionals', 'm', 29, 'Software Engineer', 'casual_shirt_trousers', '#547aa5', '#21262d', 'solid', ['lanyard', 'watch', 'backpack'], 'stubble', '#151212', 'rpm_male_preview.glb', 1.78, 'average', 'professional', ['ഇൻഫോപാർക്കിൽ മീറ്റിംഗ് ഉണ്ട്.', 'വർക്ക് ഫ്രം ഹോം കഴിഞ്ഞു.']),
    ('krl_069', 'Meera Raj IT', 'മീര രാജ്', 'professionals', 'f', 28, 'Product Manager', 'churidar', '#2d586e', '#eef0f2', 'solid', ['lanyard', 'glasses', 'watch'], 'pottu', '#161212', 'rpm_female_aurora.glb', 1.63, 'slim', 'professional', ['ഡെമോ 4 മണിക്കാണ്.', 'കോഫി കുടിക്കാം!']),
    ('krl_070', 'Thomas Advocate', 'തോമസ് മാത്യു', 'professionals', 'm', 44, 'High Court Advocate', 'casual_shirt_trousers', '#f4f6f8', '#1c1e21', 'solid', ['glasses', 'watch', 'book'], 'mustache', '#292625', 'rpm_male_preview.glb', 1.76, 'average', 'professional', ['കോടതിയിലേക്ക് ലേറ്റായി.', 'ഫയലുകൾ എടുത്തു.']),

    # =========================================================================
    # BATCH 8: professionals (5: 071..075) + teachers_healthcare (5: 076..080)
    # =========================================================================
    ('krl_071', 'Nisha Bank', 'നിഷ മേനോൻ', 'professionals', 'f', 34, 'Bank Officer', 'kasavu_saree', '#22496b', '#f2eadb', 'kasavu', ['glasses', 'lanyard', 'watch'], 'pottu', '#181414', 'rpm_female_brunette.glb', 1.61, 'average', 'professional', ['അക്കൗണ്ട് വേരിഫിക്കേഷൻ കഴിഞ്ഞു.', 'ടോക്കൺ നമ്പർ ശ്രദ്ധിക്കൂ.']),
    ('krl_072', 'Gautham CA', 'ഗൗതം കൃഷ്ണ', 'professionals', 'm', 33, 'Chartered Accountant', 'casual_shirt_trousers', '#e9edf0', '#2a2e35', 'solid', ['glasses', 'watch'], 'clean', '#161313', 'rpm_male_preview.glb', 1.77, 'slim', 'professional', ['ടാക്സ് ഫയലിംഗ് ലാസ്റ്റ് ഡേറ്റ് അടുത്തു.', 'എല്ലാം ഓക്കേ ആണ്.']),
    ('krl_073', 'Sajna HR', 'സജ്ന അബ്ദുള്ള', 'professionals', 'f', 31, 'HR Executive', 'churidar', '#6b2c4e', '#f2e8dc', 'solid', ['lanyard', 'watch'], 'clean', '#141111', 'rpm_female_celeste.glb', 1.64, 'average', 'professional', ['ഇന്റർവ്യൂ ഷെഡ്യൂൾ ചെയ്തു.', 'വെൽക്കം ടു കൊച്ചി ഓഫീസ്!']),
    ('krl_074', 'Prashanth Arch', 'പ്രശാന്ത് വർമ്മ', 'professionals', 'm', 38, 'Civil Architect', 'casual_shirt_trousers', '#343a40', '#4f4a40', 'solid', ['glasses', 'sunglasses', 'watch'], 'beard', '#1b1918', 'rpm_male_preview.glb', 1.80, 'average', 'professional', ['ചാറ്റൽ മഴ ആയതുകൊണ്ട് ഡ്രൈനേജ് നോക്കാം.', 'നാടൻ ശൈലി മനോഹരമാണ്.']),
    ('krl_075', 'Vidya Journalist', 'വിദ്യ ലാൽ', 'professionals', 'f', 29, 'News Reporter', 'churidar', '#b83227', '#23262b', 'solid', ['lanyard', 'backpack'], 'clean', '#171313', 'rpm_female_aurora.glb', 1.62, 'slim', 'professional', ['ലൈവ് റിപ്പോർട്ടിന് സമയമായി!', 'കൃത്യമായ വിവരം വേണം.']),

    ('krl_076', 'Latha Teacher', 'ലത ടീച്ചർ', 'teachers_healthcare', 'f', 43, 'High School Teacher', 'kasavu_saree', '#1e4d35', '#f5efe0', 'kasavu', ['glasses', 'mullappoo', 'book'], 'pottu', '#211d1c', 'rpm_female_aurora.glb', 1.60, 'average', 'teacher_healthcare', ['ക്ലാസ്സിൽ നിശബ്ദത പാലിക്കൂ!', 'നാളെ ടെസ്റ്റ് ഉണ്ട്.']),
    ('krl_077', 'Dr. Vivek Nair', 'ഡോ. വിവേക് നായർ', 'teachers_healthcare', 'm', 39, 'General Physician', 'doctor_coat', '#f5f7f8', '#222831', 'solid', ['stethoscope', 'glasses', 'watch'], 'stubble', '#181515', 'rpm_male_preview.glb', 1.78, 'average', 'teacher_healthcare', ['പനി ഉണ്ടോ? ഒന്ന് പരിശോധിക്കാം.', 'വെള്ളം ധാരാളം കുടിക്കൂ.']),
    ('krl_078', 'Nurse Bindu', 'ബിന്ദു സിസ്റ്റർ', 'teachers_healthcare', 'f', 32, 'Staff Nurse', 'doctor_coat', '#eef5f7', '#dfe8ec', 'solid', ['stethoscope', 'lanyard', 'watch'], 'clean', '#181414', 'rpm_female_brunette.glb', 1.61, 'slim', 'teacher_healthcare', ['മരുന്ന് കൃത്യസമയത്ത് കഴിക്കണം.', 'റിപ്പോർട്ട് ഡോക്ടറെ കാണിക്കാം.']),
    ('krl_079', 'Prof. Kurian', 'പ്രൊഫ. കുര്യൻ', 'teachers_healthcare', 'm', 56, 'College Professor', 'casual_shirt_trousers', '#ebe2ce', '#35373b', 'solid', ['glasses', 'book', 'watch'], 'mustache', '#7d7a77', 'rpm_male_preview.glb', 1.74, 'average', 'teacher_healthcare', ['നല്ല ചോദ്യം, നമുക്ക് ചർച്ച ചെയ്യാം.', 'അറ്റൻഡൻസ് പ്രധാനമാണ്.']),
    ('krl_080', 'Dr. Fathima Beevi', 'ഡോ. ഫാത്തിമ ബീവി', 'teachers_healthcare', 'f', 36, 'Pediatrician', 'doctor_coat', '#f4f7f7', '#1f5a66', 'solid', ['stethoscope', 'glasses'], 'clean', '#171313', 'rpm_female_celeste.glb', 1.62, 'average', 'teacher_healthcare', ['പേടിക്കണ്ട മോളേ, ഇപ്പൊ ശരിയാവും.', 'വാക്സിനേഷൻ റെക്കോർഡ് നോക്കാം.']),

    # =========================================================================
    # BATCH 9: teachers_healthcare (1: 081) + police (4: 082..085) + workers (5: 086..090)
    # =========================================================================
    ('krl_081', 'Asha Worker Suma', 'സുമ', 'teachers_healthcare', 'f', 38, 'ASHA Health Worker', 'cotton_saree', '#2f6b99', '#2b618c', 'floral_border', ['book', 'lanyard'], 'pottu', '#1e1a1a', 'rpm_female_aurora.glb', 1.58, 'average', 'teacher_healthcare', ['വീട്ടിൽ ആർക്കെങ്കിലും പനിയുണ്ടോ?', 'പൾസ് പോളിയോ ക്യാമ്പ് ഉണ്ട്.']),

    ('krl_082', 'SI Rajesh Kumar', 'എസ്.ഐ. രാജേഷ്', 'police', 'm', 42, 'Kerala Police SI', 'police_uniform', '#a89062', '#7d6945', 'khaki', ['police_cap', 'sunglasses', 'watch'], 'mustache', '#181515', 'rpm_male_preview.glb', 1.82, 'broad', 'police', ['ലൈസൻസ് എവിടെ?', 'നിയമം പാലിക്കൂ, വേഗത കുറയ്കൂ!']),
    ('krl_083', 'CPO Haridas', 'സി.പി.ഒ. ഹരിദാസ്', 'police', 'm', 34, 'Traffic Police Officer', 'police_uniform', '#e8edf2', '#26384d', 'solid', ['police_cap', 'sunglasses', 'watch'], 'mustache', '#161414', 'rpm_male_preview.glb', 1.79, 'broad', 'police', ['ഹെൽമെറ്റ് എവിടെ?', 'സീബ്രാ ക്രോസ്സിംഗ് ശ്രദ്ധിക്കൂ!']),
    ('krl_084', 'WCPO Soumya', 'സൗമ്യ പോലീസ്', 'police', 'f', 31, 'Kerala Police Officer', 'police_uniform', '#a89062', '#7d6945', 'khaki', ['police_cap', 'watch'], 'clean', '#161212', 'rpm_female_aurora.glb', 1.66, 'average', 'police', ['എന്താണ് പ്രശ്നം? ധൈര്യമായി പറയൂ.', 'സേഫ്റ്റി ഫസ്റ്റ്!']),
    ('krl_085', 'Guard Balakrishnan', 'ബാലകൃഷ്ണൻ', 'police', 'm', 55, 'Security Guard', 'khaki_uniform', '#466a8f', '#253140', 'solid', ['police_cap', 'watch'], 'mustache', '#595653', 'rpm_male_preview.glb', 1.72, 'average', 'police', ['വിസിറ്റർ രജിസ്റ്ററിൽ ഒപ്പിടൂ.', 'പാർക്കിംഗ് അപ്പുറത്താണ്.']),

    ('krl_086', 'Ramesh Mason', 'രമേശ്', 'workers', 'm', 39, 'Construction Mason', 'worker_gear', '#d9721e', '#3c4045', 'solid', ['hardhat', 'thorthu'], 'stubble', '#181515', 'rpm_male_preview.glb', 1.73, 'broad', 'worker', ['സിമന്റ് കൂട്ട് റെഡിയായി!', 'സേഫ്റ്റി ഹെൽമെറ്റ് മറക്കണ്ട.']),
    ('krl_087', 'Shibu Electrician', 'ഷിബു', 'workers', 'm', 34, 'KSEB Lineman', 'worker_gear', '#c9a61c', '#29323d', 'solid', ['hardhat', 'watch'], 'mustache', '#151313', 'rpm_male_preview.glb', 1.75, 'average', 'worker', ['ലൈൻ കട്ട് ചെയ്തിട്ടുണ്ട്, പേടിക്കണ്ട.', 'കണക്ഷൻ ഇപ്പൊ ശരിയാക്കാം.']),
    ('krl_088', 'Santhosh Plumber', 'സന്തോഷ്', 'workers', 'm', 42, 'Plumber', 'worker_gear', '#3d6380', '#2b2e33', 'solid', ['thorthu'], 'beard', '#22201f', 'rpm_male_preview.glb', 1.71, 'average', 'worker', ['പൈപ്പ് ലീക്ക് കണ്ടുപിടിച്ചു.', 'വാൽവ് ഒന്ന് അടക്കൂ.']),
    ('krl_089', 'Kamala Worker', 'കമല', 'workers', 'f', 44, 'Road Maintenance Worker', 'cotton_saree', '#e08b22', '#c76f1c', 'solid', ['headwrap', 'thorthu'], 'clean', '#24201f', 'rpm_female_brunette.glb', 1.56, 'average', 'worker', ['വെയിൽ മൂത്തു, കുറച്ചു വെള്ളം കുടിക്കാം.', 'പണി വൈകുന്നേരം തീരും.']),
    ('krl_090', 'Unni Painter', 'ഉണ്ണി', 'workers', 'm', 31, 'House Painter', 'worker_gear', '#e2ded5', '#52575e', 'solid', ['headwrap'], 'stubble', '#171414', 'rpm_male_preview.glb', 1.72, 'slim', 'worker', ['സെക്കൻഡ് കോട്ട് അടിക്കുവാ.', 'മഴ വരാതിരുന്നാൽ മതി!']),

    # =========================================================================
    # BATCH 10: children (5: 091..095) + community_figures (5: 096..100)
    # =========================================================================
    ('krl_091', 'Kichu', 'കിച്ചു', 'children', 'm', 10, 'Primary School Boy', 'school_uniform', '#eef2f5', '#223859', 'solid', ['backpack'], 'clean', '#141212', 'rpm_male_preview.glb', 1.36, 'child', 'child', ['സ്കൂൾ ബസ് പോയോ?', 'വീട്ടിൽ പോയിട്ട് കളിക്കാം!']),
    ('krl_092', 'Malutty', 'മാളൂട്ടി', 'children', 'f', 11, 'School Girl', 'school_uniform', '#eef2f5', '#254f7a', 'solid', ['backpack', 'mullappoo'], 'clean', '#151212', 'rpm_female_aurora.glb', 1.39, 'child', 'child', ['ഐസ്ക്രീം വാങ്ങിത്തരുമോ?', 'ഇന്ന് ഡ്രോയിംഗ് ക്ലാസ്സ് ഉണ്ട്!']),
    ('krl_093', 'Appu', 'അപ്പു', 'children', 'm', 13, 'Teen School Boy', 'school_uniform', '#e8edf2', '#3a4149', 'solid', ['backpack', 'watch'], 'clean', '#161313', 'rpm_male_street.glb', 1.52, 'child', 'child', ['ക്രിക്കറ്റ് കളിക്കാൻ വാ!', 'ഹോംവർക്ക് കഴിഞ്ഞിട്ടില്ല.']),
    ('krl_094', 'Diya Mol', 'ദിയ മോൾ', 'children', 'f', 12, 'School Girl', 'school_uniform', '#f2f5f7', '#5e2330', 'solid', ['backpack', 'book'], 'clean', '#151212', 'rpm_female_aurora.glb', 1.44, 'child', 'child', ['അമ്മ വരാറായി.', 'പൂച്ചക്കുട്ടിയെ കണ്ടോ?']),
    ('krl_095', 'Aadhi Teen', 'ആദി', 'children', 'm', 15, 'High School Teen', 'streetwear', '#2b5876', '#212428', 'jersey', ['backpack', 'headphones'], 'clean', '#141212', 'rpm_male_preview.glb', 1.59, 'youth', 'child', ['ഫുട്ബോൾ മാച്ച് കണ്ടോ?', 'പുതിയ ഫോൺ കിട്ടി!']),

    ('krl_096', 'Keshavan Ward', 'കേശവൻ നായർ', 'community_figures', 'm', 58, 'Local Ward Member', 'kasavu_mundu', '#f7f5ee', '#f5f0e3', 'kasavu', ['glasses', 'watch'], 'mustache', '#6e6b68', 'rpm_male_street.glb', 1.72, 'broad', 'community_figure', ['റോഡ് പണി അടുത്ത ആഴ്ച തുടങ്ങും!', 'പരാതിയുണ്ടെങ്കിൽ എന്നോട് പറയൂ.']),
    ('krl_097', 'Fr. Antony', 'ഫാ. ആന്റണി', 'community_figures', 'm', 52, 'Parish Priest', 'kurta_mundu', '#f2f3f5', '#f0f1f3', 'solid', ['glasses', 'book'], 'clean', '#4c4a48', 'rpm_male_preview.glb', 1.75, 'average', 'community_figure', ['സമാധാനവും നന്മയും ഉണ്ടാകട്ടെ.', 'പെരുന്നാളിന് എല്ലാവരും വരണം.']),
    ('krl_098', 'Ustad Rasheed', 'ഉസ്താദ് റഷീദ്', 'community_figures', 'm', 49, 'Community Scholar', 'kurta_mundu', '#edeae0', '#f4efe2', 'solid', ['glasses', 'book'], 'beard', '#33312f', 'rpm_male_street.glb', 1.73, 'average', 'community_figure', ['നാടിന്റെ ഐക്യമാണ് വലുത്.', 'എല്ലാവർക്കും നമസ്കാരം.']),
    ('krl_099', 'Swami Krishnan', 'സ്വാമി കൃഷ്ണൻ', 'community_figures', 'm', 61, 'Temple Trustee', 'kasavu_mundu', '#d97a29', '#f5f0e2', 'kasavu', ['thorthu', 'glasses'], 'mustache', '#969390', 'rpm_male_preview.glb', 1.70, 'slim', 'community_figure', ['ഉത്സവം ഭംഗിയായി നടത്താം!', 'ക്ഷേത്രത്തിലേക്ക് സ്വാഗതം.']),
    ('krl_100', 'Valsala Chechi', 'വത്സല ചേച്ചി', 'community_figures', 'f', 48, 'Kudumbashree President', 'kasavu_saree', '#21593c', '#f5efe0', 'kasavu', ['glasses', 'book', 'lanyard'], 'pottu', '#24201f', 'rpm_female_brunette.glb', 1.60, 'average', 'community_figure', ['കുടുംബശ്രീ മീറ്റിംഗ് മൂന്നു മണിക്കാണ്!', 'എല്ലാവരും സഹകരിക്കണം.']),
]

def main():
    assert len(CHARACTERS) == 100, f'Expected 100 characters, got {len(CHARACTERS)}'
    roster = []
    counts = {}
    ids = set()
    for idx, row in enumerate(CHARACTERS):
        (cid, name, ml, cat, gender, age, occ, gtype, top_hex, bot_hex, pat,
         accs, face, hair, rig, height, build, behav, lines) = row
        assert cid not in ids, f'Duplicate ID {cid}'
        ids.add(cid)
        batch = (idx // 10) + 1
        skin = SKIN_TONES[idx % len(SKIN_TONES)]
        age_grp = (
            'child' if age <= 12 else
            'teen' if age <= 17 else
            'young_adult' if age <= 29 else
            'adult' if age <= 59 else
            'senior'
        )
        desc = f"{gtype.replace('_', ' ').title()} ({pat}), top {top_hex}, bottom {bot_hex}" + (
            f", with {', '.join(accs)}" if accs else ""
        )
        entry = {
            'id': cid,
            'batch': batch,
            'name': name,
            'malayalam_name': ml,
            'category': cat,
            'age_group': age_grp,
            'age': age,
            'occupation': occ,
            'gender': gender,
            'base_rig': rig,
            'height': height,
            'build': build,
            'skin_hex': skin,
            'hair_hex': hair,
            'facial_detail': face,
            'garment_type': gtype,
            'top_palette': top_hex,
            'bottom_palette': bot_hex,
            'pattern': pat,
            'accessories': accs,
            'behaviour_category': behav,
            'clothing_description': desc,
            'model_file': f'characters/{cat}/{cid}.glb',
            'dialogue': lines,
        }
        roster.append(entry)
        counts[cat] = counts.get(cat, 0) + 1

    expected = {
        'elders': 10, 'youth': 15, 'students': 10, 'shopkeepers': 8,
        'drivers': 8, 'fishermen': 8, 'farmers': 8, 'professionals': 8,
        'teachers_healthcare': 6, 'police': 4, 'workers': 5,
        'children': 5, 'community_figures': 5,
    }
    assert counts == expected, f'Category mismatch: {counts} vs {expected}'
    os.makedirs('kerala_npc_library/manifests', exist_ok=True)
    with open('kerala_npc_library/manifests/roster_100.json', 'w', encoding='utf-8') as f:
        json.dump({'total': len(roster), 'counts': counts, 'characters': roster}, f, indent=2, ensure_ascii=False)
    print(f'WROTE roster_100.json: {len(roster)} characters across {len(counts)} categories')
    for k, v in counts.items():
        print(f'  {k:22s}: {v}')

if __name__ == '__main__':
    main()
