"""Render the decision worksheets into the production output and sitemap."""
import csv
from dataclasses import dataclass
from io import StringIO
import html
import json
from pathlib import Path
import sys
from urllib.parse import quote
import xml.etree.ElementTree as ET

NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
ET.register_namespace("", NS)
SECTION = "decision-worksheets"
EDITORIAL_TITLES = {
    '/decision-worksheets/design-cost-sleeping-loft/': 'Sleeping Loft Airbnb Interior Design Cost Worksheet',
    '/decision-worksheets/design-cost-suburban-home/': 'Suburban Home Airbnb Interior Design Cost Worksheet',
    '/decision-worksheets/design-cost-tiny-home/': 'Tiny Home Airbnb Interior Design Cost Worksheet',
    '/decision-worksheets/design-cost-work-retreat/': 'Work Retreat Vacation Rental Furnishing Cost Worksheet',
    '/decision-worksheets/design-cost-log-home/': 'Log Home Airbnb Interior Design Cost Worksheet',
    '/decision-worksheets/design-cost-outdoor-kitchen/': 'Airbnb Outdoor Kitchen Furnishing Cost Worksheet',
    '/decision-worksheets/design-cost-rural-farmhouse/': 'Rural Farmhouse Airbnb Interior Design Cost Worksheet',
    '/decision-worksheets/design-cost-converted-garage/': 'Garage Conversion Airbnb Furnishing Cost Worksheet',
    '/decision-worksheets/design-cost-hillside-home/': 'Hillside Home Airbnb Interior Design Cost Worksheet',
    '/decision-worksheets/design-cost-golf-resort-condo/': 'Golf Resort Condo Airbnb Interior Design Cost Worksheet',
    '/decision-worksheets/design-cost-bungalow/': 'Bungalow Airbnb Interior Design Cost Worksheet',
    '/decision-worksheets/design-cost-canal-home/': 'Canal Home Airbnb Interior Design Cost Worksheet',
    '/decision-worksheets/design-cost-courtyard-property/': 'Courtyard Rental Interior Design Cost Worksheet',
    '/decision-worksheets/furniture-package-log-home/': 'Log Home Airbnb Furniture Package Worksheet',
    '/decision-worksheets/furniture-package-rural-farmhouse/': 'Rural Farmhouse Airbnb Furniture Package Worksheet',
    '/decision-worksheets/furniture-package-suburban-home/': 'Suburban Home Airbnb Furniture Package Worksheet',
    '/decision-worksheets/furniture-package-penthouse/': 'Penthouse Airbnb Furniture Package Worksheet',
    '/decision-worksheets/furniture-package-outdoor-kitchen/': 'Airbnb Outdoor Kitchen Furniture Package Worksheet',
    '/decision-worksheets/furniture-package-golf-resort-condo/': 'Golf Resort Condo Airbnb Furniture Package Worksheet',
    '/decision-worksheets/furniture-package-townhouse/': 'Townhouse Airbnb Furniture Package Worksheet',
    '/decision-worksheets/furniture-package-work-retreat/': 'Work Retreat Airbnb Furniture Package Worksheet',
    '/decision-worksheets/furniture-package-sleeping-loft/': 'Airbnb Sleeping Loft Furniture Package Worksheet',
}
EDITORIAL_DESCRIPTIONS = {
    '/decision-worksheets/design-cost-sleeping-loft/': 'Budget a sleeping loft for installation, measured access, retained bedding, and future component replacements.',
    '/decision-worksheets/design-cost-suburban-home/': 'Compare suburban rental furnishing budgets by what you keep, which rooms share stock, and when design and installation payments come due.',
    '/decision-worksheets/design-cost-tiny-home/': 'Compare tiny home rental design and installed furnishing costs for fixed or convertible furniture, including delivery, repairs, and reset labor.',
    '/decision-worksheets/design-cost-work-retreat/': 'Budget a work retreat for quiet calls, team collaboration, meals, and overnight stays. Compare design fees, installation, and recurring room resets.',
    '/decision-worksheets/design-cost-log-home/': 'Compare fitted and freestanding furnishing costs for a log home rental. Budget design, measured fit, repairs, and service access.',
    '/decision-worksheets/design-cost-outdoor-kitchen/': 'Build an Airbnb outdoor kitchen furniture budget. Separate movable furnishings, storage and delivery from fixed equipment and trade work.',
    '/decision-worksheets/design-cost-rural-farmhouse/': 'Compare rural farmhouse design costs for retained, local, and shipped pieces, including freight, receiving, and payment timing.',
    '/decision-worksheets/design-cost-converted-garage/': 'Compare furnishing costs for a garage conversion rental. Separate design fees, storage and furniture installation from building work.',
    '/decision-worksheets/design-cost-hillside-home/': 'Budget hillside rental design by comparing transfer trucks, carrying labor, modular pieces, and the cost of a return trip.',
    '/decision-worksheets/design-cost-golf-resort-condo/': 'Compare golf condo furnishing costs for retained and new pieces, equipment storage, building delivery, and recurring replacements.',
    '/decision-worksheets/design-cost-bungalow/': 'Budget bungalow rental design by comparing retaining, refitting, and replacing furniture in compact rooms with fixed storage.',
    '/decision-worksheets/design-cost-canal-home/': 'Compare canal-home furnishing costs by interior scope, actual outdoor exposure, managed receiving, and replacements.',
    '/decision-worksheets/design-cost-courtyard-property/': 'Budget furnishing by separate entries and shared courtyard space. Compare design fees, delivery stops, and reserve allowances.',
    '/decision-worksheets/furniture-package-log-home/': 'Choose a log home rental furniture package around irregular walls, freestanding storage, accessible lighting, and replacement parts.',
    '/decision-worksheets/furniture-package-rural-farmhouse/': 'Compare rural farmhouse furnishing packages by room inventory, local substitutions, remote freight, and who receives and installs each shipment.',
    '/decision-worksheets/furniture-package-suburban-home/': 'Compare whole-home and room-by-room furnishing packages for a suburban rental, including retained furniture, shared parts, and bedroom signoff.',
    '/decision-worksheets/furniture-package-penthouse/': 'Compare penthouse furniture packages by modular fit, occupied seat height, views, receiving plans, and room-by-room signoff.',
    '/decision-worksheets/furniture-package-outdoor-kitchen/': 'Choose movable outdoor kitchen furniture for dining, serving and storage. Compare placement, outdoor exposure, care, and installed quotes.',
    '/decision-worksheets/furniture-package-golf-resort-condo/': 'Compare furniture packages for a golf condo by bag storage, wet gear, guest circulation, delivery access, and installed inventory.',
    '/decision-worksheets/furniture-package-townhouse/': 'Choose a townhouse rental furniture package floor by floor. Compare carton clearances, stair carry, staged delivery, and placement costs.',
    '/decision-worksheets/furniture-package-work-retreat/': 'Compare work retreat furniture packages for quiet calls, collaboration and meals. Specify what stays in place and what staff must reset.',
    '/decision-worksheets/furniture-package-sleeping-loft/': 'Choose a sleeping-loft furniture package by checking carton fit, bed assembly, clearance for linen changes, and replacement access.',
    '/decision-worksheets/design-cost-barn-conversion/': 'Compare barn conversion rental design costs, including measurement, furniture fit around irregular walls and lofts, labor and reserve.',
    '/decision-worksheets/design-cost-basement-suite/': 'Budget basement-suite rental design around carry-in dimensions, readiness checks, retained furniture, and staged installation costs.',
    '/decision-worksheets/design-cost-carriage-house/': 'Compare carriage house design fees and installed furnishing costs for ground-floor receiving, upstairs transfers, and modular alternatives.',
    '/decision-worksheets/furniture-package-lake-house/': 'Compare a lake house furniture package for indoor living, porch seating, wet-gear storage, off-season care and installed delivery costs.',
    '/decision-worksheets/furniture-package-occupied-refresh/': 'Choose a furniture package for an occupied rental refresh. Check what to keep, when replacements can arrive, and how to accept rooms between stays.',
    '/decision-worksheets/furniture-package-two-bedroom-refresh/': 'Compare packages for a two-bedroom refresh by exact bed dimensions, bedding and spare compatibility, retained pieces and return terms.',
    '/decision-worksheets/design-cost-desert-retreat/': 'Budget a desert vacation rental around outdoor exposure, usable shade, remote receiving, and the cost of replacing worn pieces.',
    '/decision-worksheets/design-cost-group-retreat/': 'Compare group retreat furnishing costs by sleeping, dining, and meeting capacity. Price installation, retained furniture, and reserve needs.',
    '/decision-worksheets/design-cost-pet-friendly/': 'Compare pet-friendly rental design fees, installed furniture, and the recurring cost of laundering covers or replacing pieces.',
    '/decision-worksheets/furniture-package-game-room/': 'Compare game room furniture packages by playing clearance, exact equipment, assembly, replacement parts, and installed bid cost.',
    '/decision-worksheets/furniture-package-hillside-home/': 'Choose a hillside rental furniture package by testing carton dimensions and comparing modular pieces, transfer delivery, and room-by-room placement.',
    '/decision-worksheets/furniture-package-mountain-cabin/': 'Choose a mountain cabin furniture package for winter arrivals, group meals, and room resets. Compare remote delivery, spares, and installed costs.',
    '/decision-worksheets/design-cost-new-construction/': 'Budget a new-build rental furnishing project. Compare design fees, deposit dates, and what a delayed handover can cost before you approve orders.',
    '/decision-worksheets/design-cost-luxury-rental/': 'Compare installed costs by room for a luxury rental, including finish upgrades, design fees, and an allowance for replacing hard-to-match items.',
    '/decision-worksheets/design-cost-penthouse/': 'Budget penthouse furnishing around elevator reservations, dedicated crews, modular delivery, and outdoor selections suited to the actual exposure.',
}
WORKSHEET_PAIR_REVISIONS = {
    f"/{SECTION}/design-cost-a-frame/": (f"/{SECTION}/furniture-package-a-frame/", 'Plan the furniture package for '),
    f"/{SECTION}/design-cost-beach-house/": (f"/{SECTION}/furniture-package-beach-house/", 'Plan the furniture package for '),
    f"/{SECTION}/design-cost-family-rental/": (f"/{SECTION}/furniture-package-family-rental/", 'Plan the furniture package for '),
    f"/{SECTION}/design-cost-game-room/": (f"/{SECTION}/furniture-package-game-room/", 'Plan the furniture package for '),
    f"/{SECTION}/design-cost-historic-home/": (f"/{SECTION}/furniture-package-historic-home/", 'Plan the furniture package for '),
    f"/{SECTION}/design-cost-occupied-refresh/": (f"/{SECTION}/furniture-package-occupied-refresh/", 'Plan the furniture package for '),
    f"/{SECTION}/design-cost-penthouse/": (f"/{SECTION}/furniture-package-penthouse/", 'Plan the furniture package for '),
    f"/{SECTION}/design-cost-pool-rental/": (f"/{SECTION}/furniture-package-pool-rental/", 'Plan the furniture package for '),
    f"/{SECTION}/design-cost-ski-condo/": (f"/{SECTION}/furniture-package-ski-condo/", 'Plan the furniture package for '),
    f"/{SECTION}/design-cost-townhouse/": (f"/{SECTION}/furniture-package-townhouse/", 'Plan the furniture package for '),
    f"/{SECTION}/design-cost-two-bedroom-refresh/": (f"/{SECTION}/furniture-package-two-bedroom-refresh/", 'Plan the furniture package for '),
    f"/{SECTION}/design-cost-urban-condo/": (f"/{SECTION}/furniture-package-urban-condo/", 'Plan the furniture package for '),
    f"/{SECTION}/design-cost-waterfront-cabin/": (f"/{SECTION}/furniture-package-waterfront-cabin/", 'Plan the furniture package for '),
    f"/{SECTION}/furniture-package-accessible-layout/": (f"/{SECTION}/design-cost-accessible-layout/", 'Estimate design and furnishing costs for '),
    f"/{SECTION}/furniture-package-barn-conversion/": (f"/{SECTION}/design-cost-barn-conversion/", 'Estimate design and furnishing costs for '),
    f"/{SECTION}/furniture-package-basement-suite/": (f"/{SECTION}/design-cost-basement-suite/", 'Estimate design and furnishing costs for '),
    f"/{SECTION}/furniture-package-beach-house/": (f"/{SECTION}/design-cost-beach-house/", 'Estimate design and furnishing costs for '),
    f"/{SECTION}/furniture-package-canal-home/": (f"/{SECTION}/design-cost-canal-home/", 'Estimate design and furnishing costs for '),
    f"/{SECTION}/furniture-package-converted-garage/": (f"/{SECTION}/design-cost-converted-garage/", 'Estimate design and furnishing costs for '),
    f"/{SECTION}/furniture-package-duplex/": (f"/{SECTION}/design-cost-duplex/", 'Estimate design and furnishing costs for '),
    f"/{SECTION}/furniture-package-golf-resort-condo/": (f"/{SECTION}/design-cost-golf-resort-condo/", 'Estimate design and furnishing costs for '),
    f"/{SECTION}/furniture-package-group-retreat/": (f"/{SECTION}/design-cost-group-retreat/", 'Estimate design and furnishing costs for '),
    f"/{SECTION}/furniture-package-hillside-home/": (f"/{SECTION}/design-cost-hillside-home/", 'Estimate design and furnishing costs for '),
    f"/{SECTION}/furniture-package-historic-home/": (f"/{SECTION}/design-cost-historic-home/", 'Estimate design and furnishing costs for '),
    f"/{SECTION}/furniture-package-luxury-rental/": (f"/{SECTION}/design-cost-luxury-rental/", 'Estimate design and furnishing costs for '),
    f"/{SECTION}/furniture-package-new-construction/": (f"/{SECTION}/design-cost-new-construction/", 'Estimate design and furnishing costs for '),
    f"/{SECTION}/furniture-package-pet-friendly/": (f"/{SECTION}/design-cost-pet-friendly/", 'Estimate design and furnishing costs for '),
    f"/{SECTION}/furniture-package-sleeping-loft/": (f"/{SECTION}/design-cost-sleeping-loft/", 'Estimate design and furnishing costs for '),
    f"/{SECTION}/furniture-package-studio-rental/": (f"/{SECTION}/design-cost-studio-rental/", 'Estimate design and furnishing costs for '),
    f"/{SECTION}/furniture-package-suburban-home/": (f"/{SECTION}/design-cost-suburban-home/", 'Estimate design and furnishing costs for '),
    f"/{SECTION}/furniture-package-tiny-home/": (f"/{SECTION}/design-cost-tiny-home/", 'Estimate design and furnishing costs for '),
    f"/{SECTION}/furniture-package-work-retreat/": (f"/{SECTION}/design-cost-work-retreat/", 'Estimate design and furnishing costs for '),
}
WORKSHEET_PAIR_REVIEW_DATE = "2026-12-14"

EDITORIAL_REVISIONS = {
    f"/{SECTION}/designer-scope-beach-house/": ("designer-scope-beach-house.fragment", "2026-12-14"),
    f"/{SECTION}/designer-scope-ski-condo/": ("designer-scope-ski-condo.fragment", "2026-12-14"),
    f"/{SECTION}/designer-scope-urban-condo/": ("designer-scope-urban-condo.fragment", "2026-12-14"),
    f"/{SECTION}/designer-scope-occupied-refresh/": ("designer-scope-occupied-refresh.fragment", "2026-12-14"),
    f"/{SECTION}/designer-scope-lake-house/": ("designer-scope-lake-house.fragment", "2026-12-14"),
    f"/{SECTION}/designer-scope-new-construction/": ("designer-scope-new-construction.fragment", "2026-12-14"),
    f"/{SECTION}/furnishing-quote-pet-friendly/": ("furnishing-quote-pet-friendly.fragment", "2026-12-14"),
    f"/{SECTION}/furnishing-quote-outdoor-kitchen/": ("furnishing-quote-outdoor-kitchen.fragment", "2026-12-14"),
    f"/{SECTION}/furnishing-quote-duplex/": ("furnishing-quote-duplex.fragment", "2026-12-14"),
    f"/{SECTION}/furnishing-quote-a-frame/": ("furnishing-quote-a-frame.fragment", "2026-12-14"),
    f"/{SECTION}/furnishing-quote-historic-home/": ("furnishing-quote-historic-home.fragment", "2026-12-14"),
    f"/{SECTION}/furnishing-quote-mountain-cabin/": ("furnishing-quote-mountain-cabin.fragment", "2026-12-14"),
    f"/{SECTION}/furnishing-quote-lake-house/": ("furnishing-quote-lake-house.fragment", "2026-12-14"),
    f"/{SECTION}/furnishing-quote-game-room/": ("furnishing-quote-game-room.fragment", "2026-12-14"),
    f"/{SECTION}/furnishing-quote-new-construction/": ("furnishing-quote-new-construction.fragment", "2026-12-14"),
    f"/{SECTION}/design-cost-sleeping-loft/": ("sleeping-loft-design-cost.fragment", "2026-12-14"),
    f"/{SECTION}/design-cost-suburban-home/": ("suburban-home-design-cost.fragment", "2026-12-14"),
    f"/{SECTION}/design-cost-tiny-home/": ("tiny-home-design-cost.fragment", "2026-12-14"),
    f"/{SECTION}/design-cost-work-retreat/": ("work-retreat-design-cost.fragment", "2026-12-14"),
    f"/{SECTION}/design-cost-log-home/": ("log-home-design-cost.fragment", "2026-12-14"),
    f"/{SECTION}/design-cost-outdoor-kitchen/": ("outdoor-kitchen-design-cost.fragment", "2026-12-14"),
    f"/{SECTION}/design-cost-rural-farmhouse/": ("rural-farmhouse-design-cost.fragment", "2026-12-14"),
    f"/{SECTION}/design-cost-converted-garage/": ("converted-garage-design-cost.fragment", "2026-12-14"),
    f"/{SECTION}/design-cost-hillside-home/": ("hillside-home-design-cost.fragment", "2026-12-14"),
    f"/{SECTION}/design-cost-golf-resort-condo/": ("golf-resort-condo-design-cost.fragment", "2026-12-14"),
    f"/{SECTION}/design-cost-bungalow/": ("bungalow-design-cost.fragment", "2026-12-14"),
    f"/{SECTION}/design-cost-canal-home/": ("canal-home-design-cost.fragment", "2026-12-14"),
    f"/{SECTION}/design-cost-courtyard-property/": ("courtyard-property-design-cost.fragment", "2026-12-14"),
    f"/{SECTION}/furniture-package-log-home/": ("log-home-package.fragment", "2026-12-14"),
    f"/{SECTION}/furniture-package-rural-farmhouse/": ("rural-farmhouse-package.fragment", "2026-12-14"),
    f"/{SECTION}/furniture-package-suburban-home/": ("suburban-home-package.fragment", "2026-12-14"),
    f"/{SECTION}/furniture-package-penthouse/": ("penthouse-package.fragment", "2026-12-14"),
    f"/{SECTION}/furniture-package-outdoor-kitchen/": ("outdoor-kitchen-package.fragment", "2026-12-14"),
    f"/{SECTION}/furniture-package-golf-resort-condo/": ("golf-resort-condo-package.fragment", "2026-12-14"),
    f"/{SECTION}/furniture-package-townhouse/": ("townhouse-package.fragment", "2026-12-14"),
    f"/{SECTION}/furniture-package-work-retreat/": ("work-retreat-package.fragment", "2026-12-14"),
    f"/{SECTION}/furniture-package-sleeping-loft/": ("sleeping-loft-package.fragment", "2026-12-14"),
    f"/{SECTION}/design-cost-barn-conversion/": ("barn-conversion-design-cost.fragment", "2026-12-14"),
    f"/{SECTION}/design-cost-basement-suite/": ("basement-suite-design-cost.fragment", "2026-12-14"),
    f"/{SECTION}/design-cost-carriage-house/": ("carriage-house-design-cost.fragment", "2026-12-14"),
    f"/{SECTION}/furniture-package-lake-house/": ("lake-house-package.fragment", "2026-12-14"),
    f"/{SECTION}/furniture-package-occupied-refresh/": ("occupied-refresh-package.fragment", "2026-12-14"),
    f"/{SECTION}/furniture-package-two-bedroom-refresh/": ("two-bedroom-refresh-package.fragment", "2026-12-14"),
    f"/{SECTION}/design-cost-desert-retreat/": ("desert-retreat-design-cost.fragment", "2026-12-14"),
    f"/{SECTION}/design-cost-group-retreat/": ("group-retreat-design-cost.fragment", "2026-12-14"),
    f"/{SECTION}/design-cost-pet-friendly/": ("pet-friendly-design-cost.fragment", "2026-12-14"),
    f"/{SECTION}/furniture-package-game-room/": ("game-room-package.fragment", "2026-12-14"),
    f"/{SECTION}/furniture-package-hillside-home/": ("hillside-home-package.fragment", "2026-12-14"),
    f"/{SECTION}/furniture-package-mountain-cabin/": ("mountain-cabin-package.fragment", "2026-12-14"),
    f"/{SECTION}/design-cost-new-construction/": ("new-construction-design-cost.fragment", "2026-12-14"),
    f"/{SECTION}/design-cost-luxury-rental/": ("luxury-rental-design-cost.fragment", "2026-12-14"),
    f"/{SECTION}/design-cost-penthouse/": ("penthouse-design-cost.fragment", "2026-12-14"),
    f"/{SECTION}/furniture-package-tiny-home/": ("tiny-home-package.fragment", "2026-12-14"),
    f"/{SECTION}/design-cost-studio-rental/": ("studio-rental-design-cost.fragment", "2026-12-14"),
    f"/{SECTION}/design-cost-longer-stays/": ("longer-stays-design-cost.fragment", "2026-12-14"),
    f"/{SECTION}/furniture-package-new-construction/": ("new-construction-package.fragment", "2026-12-14"),
    f"/{SECTION}/furniture-package-pool-rental/": ("pool-rental-package.fragment", "2026-12-14"),
    f"/{SECTION}/design-cost-duplex/": ("duplex-design-cost.fragment", "2026-12-14"),
    f"/{SECTION}/furniture-package-longer-stays/": ("longer-stays-package.fragment", "2026-12-14"),
    f"/{SECTION}/turnkey-furnishing-ski-condo/": ("ski-condo-turnkey-furnishing-depth.fragment", "2026-12-14"),
    f"/{SECTION}/turnkey-furnishing-urban-condo/": ("urban-condo-turnkey-furnishing-depth.fragment", "2026-12-14"),
    f"/{SECTION}/furnishing-quote-two-bedroom-refresh/": ("two-bedroom-refresh-furnishing-quote-depth.fragment", "2026-12-14"),
    f"/{SECTION}/furniture-package-group-retreat/": ("group-retreat-furniture-package-depth.fragment", "2026-12-14"),
    f"/{SECTION}/design-cost-lake-house/": ("lake-house-design-cost-depth.fragment", "2026-12-14"),
    f"/{SECTION}/furniture-package-studio-rental/": ("studio-rental-furniture-package-depth.fragment", "2026-12-14"),
    f"/{SECTION}/design-cost-mountain-cabin/": ("mountain-cabin-design-cost-depth.fragment", "2026-12-14"),
    f"/{SECTION}/furniture-package-luxury-rental/": ("luxury-rental-furniture-package-depth.fragment", "2026-12-14"),
    f"/{SECTION}/design-cost-accessible-layout/": ("accessible-layout-design-cost-depth.fragment", "2026-12-14"),
    f"/{SECTION}/furniture-package-pet-friendly/": ("pet-friendly-furniture-package-depth.fragment", "2026-12-14"),
    f"/{SECTION}/design-cost-game-room/": ("game-room-design-cost-depth.fragment", "2026-12-14"),
    f"/{SECTION}/design-cost-pool-rental/": ("pool-rental-design-cost-depth.fragment", "2026-12-14"),
    f"/{SECTION}/design-cost-two-bedroom-refresh/": ("two-bedroom-refresh-design-cost-depth.fragment", "2026-12-14"),
    f"/{SECTION}/design-cost-occupied-refresh/": ("occupied-refresh-design-cost-depth.fragment", "2026-12-14"),
    f"/{SECTION}/furniture-package-carriage-house/": ("furniture-package-carriage-house.fragment", "2026-12-12"),
    f"/{SECTION}/furniture-package-converted-garage/": ("furniture-package-converted-garage.fragment", "2026-12-12"),
    f"/{SECTION}/furniture-package-courtyard-property/": ("furniture-package-courtyard-property.fragment", "2026-12-12"),
    f"/{SECTION}/furniture-package-basement-suite/": ("furniture-package-basement-suite.fragment", "2026-12-12"),
    f"/{SECTION}/furniture-package-barn-conversion/": ("furniture-package-barn-conversion.fragment", "2026-12-12"),
    f"/{SECTION}/furniture-package-canal-home/": ("furniture-package-canal-home.fragment", "2026-12-12"),
    f"/{SECTION}/furniture-package-bungalow/": ("furniture-package-bungalow.fragment", "2026-12-12"),
    f"/{SECTION}/furniture-package-a-frame/": ("furniture-package-a-frame.fragment", "2026-12-12"),
    f"/{SECTION}/furniture-package-accessible-layout/": ("furniture-package-accessible-layout.fragment", "2026-12-12"),
    f"/{SECTION}/furniture-package-duplex/": ("furniture-package-duplex.fragment", "2026-12-12"),
    f"/{SECTION}/furniture-package-desert-retreat/": ("furniture-package-desert-retreat.fragment", "2026-12-12"),
    f"/{SECTION}/furniture-package-historic-home/": ("furniture-package-historic-home.fragment", "2026-12-12"),
    f"/{SECTION}/furnishing-quote-waterfront-cabin/": ("furnishing-quote-waterfront-cabin.fragment", "2026-12-12"),
    f"/{SECTION}/furnishing-quote-ski-condo/": ("furnishing-quote-ski-condo.fragment", "2026-12-12"),
    f"/{SECTION}/furniture-package-urban-condo/": ("furniture-package-urban-condo.fragment", "2026-12-12"),
    f"/{SECTION}/furniture-package-beach-house/": ("furniture-package-beach-house.fragment", "2026-12-12"),
    f"/{SECTION}/furniture-package-ski-condo/": ("furniture-package-ski-condo.fragment", "2026-12-12"),
    f"/{SECTION}/furnishing-quote-beach-house/": ("furnishing-quote-beach-house.fragment", "2026-12-12"),
    f"/{SECTION}/furniture-package-family-rental/": ("furniture-package-family-rental.fragment", "2026-12-12"),
    f"/{SECTION}/furnishing-quote-urban-condo/": ("furnishing-quote-urban-condo.fragment", "2026-12-12"),
    f"/{SECTION}/furnishing-quote-family-rental/": ("furnishing-quote-family-rental.fragment", "2026-12-12"),
    f"/{SECTION}/design-cost-urban-condo/": ("design-cost-urban-condo.fragment", "2026-12-12"),
    f"/{SECTION}/design-cost-a-frame/": ("design-cost-a-frame.fragment", "2026-12-12"),
    f"/{SECTION}/furnishing-quote-townhouse/": ("furnishing-quote-townhouse.fragment", "2026-12-12"),
    f"/{SECTION}/furniture-package-waterfront-cabin/": ("furniture-package-waterfront-cabin.fragment", "2026-12-12"),
    f"/{SECTION}/design-cost-ski-condo/": ("design-cost-ski-condo.fragment", "2026-12-12"),
    f"/{SECTION}/design-cost-beach-house/": ("design-cost-beach-house.fragment", "2026-12-12"),
    f"/{SECTION}/design-cost-historic-home/": ("design-cost-historic-home.fragment", "2026-12-12"),
    f"/{SECTION}/furnishing-quote-occupied-refresh/": ("design-occupied-refresh-quote.fragment", "2026-12-12"),
    f"/{SECTION}/design-cost-townhouse/": ("design-cost-townhouse.fragment", "2026-12-12"),
    f"/{SECTION}/design-cost-family-rental/": ("design-cost-family-rental.fragment", "2026-12-12"),
    f"/{SECTION}/design-cost-waterfront-cabin/": ("design-cost-waterfront-cabin.fragment", "2026-12-12"),
}
START = "<!-- decision-worksheets:start -->"
END = "<!-- decision-worksheets:end -->"

BRAND = 'MyBnBDesign'
ORIGIN = 'https://www.mybnbdesign.com'
HUB = '/design-roadmap/'
HUB_LABEL = 'Airbnb design and furnishing worksheets'
STYLESHEET = '/styles.min.css'
CTA = '/book/'
CTA_LABEL = 'Book a design consultation'
REFERENCES = ['/services.html', '/best-vacation-rental-furnishing/', '/design-roadmap/scope-and-provider-selection/', '/faq-pricing.html', '/airbnb-furnishing-quotes-comparison-checklist.html', '/tools/furniture-shopping-list/', '/design-roadmap/procurement-receiving-and-claims/', '/design-roadmap/installation-photography-and-launch/', '/design-roadmap/measured-layout-and-delivery-access/', '/design-roadmap/post-launch-review-and-refresh/']

SCENARIOS = """
lake-house|a lake house|wet gear, lake-facing gathering space and indoor-outdoor circulation|entry-to-water route, drying space and actual guest count|mud, wet towels and bulky equipment bottleneck at the door
ski-condo|a ski condo|boot storage, shared access and compact seating|common-area delivery rules, winter entry route and gear dimensions|boots and jackets occupy circulation space during full occupancy
beach-house|a beach house|sand control, durable surfaces and outdoor storage|entry surfaces, rinse location and local receiving constraints|wet furnishings and sand multiply reset time between bookings
urban-condo|an urban condo|compact rooms, delivery restrictions and flexible seating|elevator dimensions, dock hours and measured floor plan|a large sofa cannot turn out of the freight elevator
desert-retreat|a desert retreat|sun exposure, shaded outdoor seating and dust control|time-of-day sun photos, fixture locations and storage dimensions|outdoor pieces degrade early or go unused through the hottest hours
mountain-cabin|a mountain cabin|dark evenings, wet gear and narrow access|night photos, entry dimensions and winter delivery availability|a large piece cannot reach the cabin during winter installation
rural-farmhouse|a rural farmhouse|group dining, uneven rooms and limited vendor coverage|door clearances, vendor travel terms and dining dimensions|an installer cannot return promptly after hardware is missing
a-frame|an A-frame cabin|sloped ceilings, loft access and limited wall clearance|sloped-wall sections, stair dimensions and bed location|a bed or seating piece fits on paper but blocks comfortable movement
tiny-home|a tiny home|storage, furniture dimensions and convertible seating|measured clearances, luggage plan and nightly sleep configuration|converting a room to sleeping use blocks the only passage
historic-home|a historic home|narrow stairs, uneven surfaces and existing character|stair turns, floor conditions and any permitted attachment methods|a freestanding or modular option is needed to avoid damaging existing finishes
new-construction|a new construction rental|delivery timing, site readiness and finish coordination|builder handoff date, utility status and cabinet dimensions|furniture arrives before floors or access are ready
waterfront-cabin|a waterfront cabin|view corridors, damp gear and weather-sensitive delivery|view angles, drying area and outdoor storage details|high-backed furniture blocks the strongest view from seated positions
townhouse|a townhouse|vertical circulation, shared walls and furniture assembly|stair turns, shared-wall locations and loading rules|noise travels between a game zone and neighboring sleeping areas
duplex|a duplex rental|unit identity, shared inventory and clear wayfinding|unit-level room lists, shared routes and matching replacement needs|orders reach the wrong unit and identical rooms remain incomplete
group-retreat|a group retreat|large-table seating, luggage and durable shared rooms|advertised occupancy, usable clearances and a turnover route|the nominal guest count exceeds usable dining and living seating
luxury-rental|a luxury rental|finish consistency, fixture service and receiving detail|finish samples, warranty documents and receiving schedule|a key finish is backordered and substitutions look inconsistent across rooms
suburban-home|a suburban rental home|family layout, owner storage and flexible guest rooms|target guest profile, room inventory and measurements|purpose-built furniture reduces flexibility for longer stays
family-rental|a family-oriented rental|bedroom adjacency, easy cleaning and practical storage|bed layout, circulation photos and the turnover process|children’s gear and luggage crowd hallways and bedrooms
pet-friendly|a pet-friendly rental|washable materials, entry cleanup and damage replacement|fabric care specifications, fence photos and entry measurements|unwashable upholstery has to be removed from service after a stay
accessible-layout|a rental with accessibility-focused design|measured routes, clearances and accurate listing information|door openings, thresholds and current route photos|furniture placement reduces the usable clearance shown in listing photos
pool-rental|a rental with a pool|towel drying, outdoor storage and clean transitions|pool-to-house route, storage plan and outdoor finish specs|wet traffic crosses primary living areas and accelerates surface wear
game-room|a rental with a game room|play clearance, sound and component durability|manufacturer dimensions, electrical locations and adjacent room layout|play space overlaps the main walking path or disturbs sleeping rooms
studio-rental|a studio rental|combined sleeping and living space, luggage and visual separation|measured plan, bed access, and seating footprint|a sleeper conversion eliminates the walking route or luggage area
longer-stays|a vacation rental set up for longer stays|work surfaces, kitchens and functional storage|outlet locations, kitchen inventory and closet measurements|the space photographs well but storage and work surfaces are insufficient
occupied-refresh|an operating Airbnb refresh|reusing furniture, staged work and booking blocks|existing room inventory, current booking calendar and delivery lead times|replacement items arrive in different weeks and extend downtime
"""

DECISIONS = """
designer-scope|Hiring an Airbnb designer|a measured brief, room inventory and a sample deliverable|Ask for a room-by-room scope with layout, selections and revision boundaries. Compare what the designer needs from you and when each approval is due.|a proposal that identifies included rooms, owner tasks and criteria for final design approval
turnkey-furnishing|Turnkey furnishing scope|a room list, delivery constraints and a proposed handoff date|Require the proposal to specify purchasing, freight, receiving, assembly, damage handling and removal. Ask what the installer considers a finished room.|an itemized furnishing scope showing every responsibility through final installation
remote-design|Remote Airbnb interior design|a dimensioned floor plan, site photos and a designated local contact|Ask who verifies field measurements, approves substitutions and answers installation questions. Agree on how local changes are recorded and reflected in the plans.|a remote handoff schedule with a measured plan, approvals and named on-site backup
design-cost|Design and furnishing budget|a room-level quantities and allowances worksheet|Break out design, products, tax, freight, receiving, assembly and installation. Keep replacement reserves and uncertain expenses separate from committed purchase orders.|a landed-cost budget that exposes allowances and discloses what is missing from the quote
furnishing-quote|Furnishing quote comparison|two written scopes normalized to the same dates and room count|Price the owner’s remaining work and compare payment milestones, change orders and damaged-item handling. Ask when pricing changes if stock is unavailable.|a side-by-side comparison of total scope, quote exclusions and owner responsibilities
furniture-package|Furniture package selection|a dimensioned furniture list and approved substitutions|Check quantities, clearances, surface care and the delivery route for each room. Ask which package items can be replaced individually and how long replacements take.|a room-level specification with dimensions, cleaning instructions and a replacement path
procurement|Furniture procurement and receiving|a purchase order log, receiving requirements and a claims process|Match line items to shipments and install locations. Document inspection before packaging disposal, then assign an owner for claims and delayed substitutions.|an order register linking vendor, delivery window, condition and open claims
installation|Installation and Airbnb setup|an access plan, crew schedule and room-by-room punch list|Sequence freight, assembly, cleaning and photography. Confirm who coordinates site access, packaging removal and return trips for incomplete work.|an installation schedule with booking blocks, vendor contacts and completion criteria
room-layout|Guest-ready room layout|a measured plan, guest-use scenarios and photos of current circulation|Walk the path guests use with luggage and estimate seating based on the actual published guest count. Mark major depths, door swings and access before placing orders.|an approved furniture plan with verified circulation, seating and delivery dimensions
refresh-plan|Airbnb redesign and replacement planning|an inventory of retained pieces, booking gaps and replacement candidates|Decide which items affect guest experience or operating effort, then sequence replacements around confirmed delivery and turnover windows.|a phased refresh schedule with keep, repair and replace decisions plus estimated downtime
"""


DECISION_NOTES = (
    ('Ask each designer to mark which drawing, specification or approval will address this issue. Compare who verifies the arrangement at the property and what counts as a revision.', 'The proposal identifies how the issue will be addressed, what you approve and which site checks are included.'),
    ('Ask the furnishing provider to price this issue under the complete scope and name the person responsible for resolving it. Check whether that work can affect the handoff date.', 'The scope assigns responsibility for delivery through completion and identifies any work that the owner still has to arrange.'),
    ('Send the same dated photos and measurements to each remote designer. Ask them to flag what they can resolve from the drawings and which checks require your local contact.', 'The handoff identifies the person who verifies site conditions, approves substitutions and answers installation questions.'),
    ('Create two room-level budget lines for this issue: the current plan and a fallback. Compare product costs, delivery, handling and installation separately for each.', 'The quote makes the cost of the fallback visible and distinguishes a documented price from a provisional allowance.'),
    ('Ask each bidder whether its quote covers addressing this issue. Put any additional owner costs in the same comparison column so exclusions do not disappear into the total.', 'The proposals are comparable on the delivered room scope, payment dates and handling of unresolved or changed items.'),
    ('Identify the first package item this issue affects. Check its dimensions and access route, and document a replacement that fits the room and the same use.', 'The package identifies what ships, which alternatives are acceptable and which pieces can be replaced without reordering the whole room.'),
    ('Flag the affected items in the receiving log and identify what the crew should photograph or measure before signing off. Note the deadline and responsible party for resolving a discrepancy.', 'Order, shipment, room and claim records can all be matched, and the next step is assigned if an item is late or damaged.'),
    ('Put the issue on the crew’s punch list and work backward from photography. Record which tasks can continue and how someone on site can verify the fix.', 'The schedule identifies any blocked tasks and includes a room-level completion check before the property is photographed.'),
    ('Mark the affected path or furniture footprint on a measured plan. Test it using the actual activities guests will perform and check that the furniture can reach its proposed location.', 'The layout preserves usable circulation and seat count and identifies any measurement still needed before an order.'),
    ('Mark the affected item or area as keep, repair or replace. Compare the disruption, lead time and installation work for two approaches before blocking the booking calendar.', 'The refresh plan identifies what can stay in service and gives each replacement a delivery window and a backup.'),
)

ADDITIONAL_SCENARIOS = """
carriage-house|a carriage-house rental|privacy, compact storage and a separate arrival route|entry photos, measured stair turns and existing storage dimensions|arrival luggage backs up at the stairs because the entry has no clear landing space
basement-suite|a basement-suite rental|lighting, low ceiling clearances and moisture-aware finishes|ceiling measurements, daylight photos and the location of mechanical access|tall pieces block the service hatch and make a narrow room feel darker
penthouse|a penthouse rental|freight access, view corridors and wind-exposed exterior space|elevator dimensions, loading hours and balcony photos|a sectional fits the room but requires a revised delivery plan to reach it
bungalow|a bungalow rental|small living rooms, porch use and flexible guest seating|measured layout, doorway widths and a list of existing pieces|extra chairs for full occupancy block the main path to the kitchen
courtyard-property|a courtyard rental|wayfinding, shared space and outdoor furniture storage|arrival photos, a marked site plan and actual outdoor dimensions|guests confuse the shared courtyard with the private entry after dark
barn-conversion|a converted barn rental|large-volume lighting, acoustics and usable gathering zones|ceiling heights, night photographs and the measured dining zone|conversations carry into sleeping areas when the central room is occupied
log-home|a log home rental|lighting against dark walls, uneven surfaces and compatible attachments|wall details, lighting locations and clearances around major furniture|the largest room appears underlit when the existing fixtures are tested after dark
canal-home|a canal-front rental|water-facing seating, drying space and salt-exposed finishes|sightline photos, waterside access route and finish care instructions|furniture blocks the water view and wet equipment accumulates near the glass doors
hillside-home|a hillside rental|delivery approach, stairs and luggage movement|driveway dimensions, stair turns and parking-to-entry measurements|an oversized shipment cannot make a driveway turn and needs a transfer crew
golf-resort-condo|a golf-resort condo rental|club storage, compact dining and restricted receiving hours|delivery rules, storage dimensions and seating plan|the proposed club storage displaces bags and shoes needed near the entrance
work-retreat|a rental set up for team retreats|work surfaces, task lighting and shared dining clearance|outlet map, chair-count inventory and measured tables|the meeting table can seat everyone but leaves no comfortable circulation during work sessions
two-bedroom-refresh|a two-bedroom rental refresh|layout continuity, retained furniture and a short turnover window|current inventory, delivery dates and measurement photos|one delayed bed frame threatens to keep an otherwise finished room out of service
sleeping-loft|a rental with a sleeping loft|stair access, furniture height and nighttime orientation|loft dimensions, stair photos and fixture locations|an assembled piece cannot turn at the loft entry and a standard-height headboard conflicts with the slope
outdoor-kitchen|a rental with an outdoor kitchen|service access, storage and sheltered dining|site plan, equipment clearances and the route for cleaning|the layout provides seating but blocks the service route used during turnover
converted-garage|a converted-garage rental|entry comfort, visual zoning and utility access|actual entry dimensions, outlet map and mechanical clearances|a furniture divider partly blocks the only easy access to utility equipment
"""
READY_WORKSHEETS = ('design-cost-barn-conversion', 'design-cost-basement-suite', 'design-cost-bungalow', 'design-cost-canal-home', 'design-cost-carriage-house', 'design-cost-converted-garage', 'design-cost-courtyard-property', 'design-cost-golf-resort-condo', 'design-cost-hillside-home', 'design-cost-log-home', 'design-cost-outdoor-kitchen', 'design-cost-penthouse', 'design-cost-sleeping-loft', 'design-cost-two-bedroom-refresh', 'design-cost-work-retreat', 'designer-scope-barn-conversion', 'designer-scope-basement-suite', 'designer-scope-bungalow', 'designer-scope-canal-home', 'designer-scope-carriage-house', 'designer-scope-converted-garage', 'designer-scope-courtyard-property', 'designer-scope-golf-resort-condo', 'designer-scope-hillside-home', 'designer-scope-log-home', 'designer-scope-outdoor-kitchen', 'designer-scope-penthouse', 'designer-scope-sleeping-loft', 'designer-scope-two-bedroom-refresh', 'designer-scope-work-retreat', 'furnishing-quote-barn-conversion', 'furnishing-quote-basement-suite', 'furnishing-quote-bungalow', 'furnishing-quote-canal-home', 'furnishing-quote-carriage-house', 'furnishing-quote-converted-garage', 'furnishing-quote-courtyard-property', 'furnishing-quote-golf-resort-condo', 'furnishing-quote-hillside-home', 'furnishing-quote-log-home', 'furnishing-quote-outdoor-kitchen', 'furnishing-quote-penthouse', 'furnishing-quote-sleeping-loft', 'furnishing-quote-two-bedroom-refresh', 'furnishing-quote-work-retreat', 'furniture-package-barn-conversion', 'furniture-package-basement-suite', 'furniture-package-bungalow', 'furniture-package-canal-home', 'furniture-package-carriage-house', 'furniture-package-converted-garage', 'furniture-package-courtyard-property', 'furniture-package-golf-resort-condo', 'furniture-package-hillside-home', 'furniture-package-log-home', 'furniture-package-outdoor-kitchen', 'furniture-package-penthouse', 'furniture-package-sleeping-loft', 'furniture-package-two-bedroom-refresh', 'furniture-package-work-retreat', 'installation-barn-conversion', 'installation-basement-suite', 'installation-bungalow', 'installation-canal-home', 'installation-carriage-house', 'installation-converted-garage', 'installation-courtyard-property', 'installation-golf-resort-condo', 'installation-hillside-home', 'installation-log-home', 'installation-outdoor-kitchen', 'installation-penthouse', 'installation-sleeping-loft', 'installation-two-bedroom-refresh', 'installation-work-retreat', 'procurement-barn-conversion', 'procurement-basement-suite', 'procurement-bungalow', 'procurement-canal-home', 'procurement-carriage-house', 'procurement-converted-garage', 'procurement-courtyard-property', 'procurement-golf-resort-condo', 'procurement-hillside-home', 'procurement-log-home', 'procurement-outdoor-kitchen', 'procurement-penthouse', 'procurement-sleeping-loft', 'procurement-two-bedroom-refresh', 'procurement-work-retreat', 'refresh-plan-barn-conversion', 'refresh-plan-basement-suite', 'refresh-plan-bungalow', 'refresh-plan-canal-home', 'refresh-plan-carriage-house', 'refresh-plan-converted-garage', 'refresh-plan-courtyard-property', 'refresh-plan-golf-resort-condo', 'refresh-plan-hillside-home', 'refresh-plan-log-home', 'refresh-plan-outdoor-kitchen', 'refresh-plan-penthouse', 'refresh-plan-sleeping-loft', 'refresh-plan-two-bedroom-refresh', 'refresh-plan-work-retreat', 'remote-design-barn-conversion', 'remote-design-basement-suite', 'remote-design-bungalow', 'remote-design-canal-home', 'remote-design-carriage-house', 'remote-design-converted-garage', 'remote-design-courtyard-property', 'remote-design-golf-resort-condo', 'remote-design-hillside-home', 'remote-design-log-home', 'remote-design-outdoor-kitchen', 'remote-design-penthouse', 'remote-design-sleeping-loft', 'remote-design-two-bedroom-refresh', 'remote-design-work-retreat', 'room-layout-barn-conversion', 'room-layout-basement-suite', 'room-layout-bungalow', 'room-layout-canal-home', 'room-layout-carriage-house', 'room-layout-converted-garage', 'room-layout-courtyard-property', 'room-layout-golf-resort-condo', 'room-layout-hillside-home', 'room-layout-log-home', 'room-layout-outdoor-kitchen', 'room-layout-penthouse', 'room-layout-sleeping-loft', 'room-layout-two-bedroom-refresh', 'room-layout-work-retreat', 'turnkey-furnishing-barn-conversion', 'turnkey-furnishing-basement-suite', 'turnkey-furnishing-bungalow', 'turnkey-furnishing-canal-home', 'turnkey-furnishing-carriage-house', 'turnkey-furnishing-converted-garage', 'turnkey-furnishing-courtyard-property', 'turnkey-furnishing-golf-resort-condo', 'turnkey-furnishing-hillside-home', 'turnkey-furnishing-log-home', 'turnkey-furnishing-outdoor-kitchen', 'turnkey-furnishing-penthouse', 'turnkey-furnishing-sleeping-loft', 'turnkey-furnishing-two-bedroom-refresh', 'turnkey-furnishing-work-retreat')


@dataclass(frozen=True)
class Scenario:
    slug: str
    description: str
    priorities: str
    evidence: str
    complication: str


@dataclass(frozen=True)
class Decision:
    slug: str
    title: str
    inputs: str
    method: str
    deliverable: str


def records(data, cls):
    return [cls(*line.split("|")) for line in data.strip().splitlines()]


def route(decision, scenario):
    return f"/{SECTION}/{decision.slug}-{scenario.slug}/"


def title(decision, scenario):
    return f"{decision.title} for {scenario.description}"


def link(url, label):
    return f'<a href="{html.escape(url, quote=True)}">{html.escape(label)}</a>'


ORIGINAL_SCENARIO_SLUGS = {item.slug for item in records(SCENARIOS, Scenario)}

FURNISHING_QUOTE_FIELDS = (
    ("Included price", "For each bidder, record the quoted total, the inventory it covers, and whether freight and tax are included."),
    ("Work you still need to buy", "Record the written price and responsible party for each excluded task. If a task has no confirmed price, keep it open."),
    ("Comparable total", "Add the priced exclusions to each bid. Before choosing, confirm both totals cover the same inventory and handoff."),
)


FURNISHING_QUOTE_EVIDENCE = {'lake-house': (('Wet-entry reset',
                 'Price drying storage, mat changes and cleanup using the same measured route.'),
                ('Lake-house delivery route',
                 'Confirm unloading location, inside carry and weather exposure for each shipment.'),
                ('Care and room acceptance',
                 'Provide care instructions, replacement part numbers and installer and manager '
                 'sign-off.')),
 'game-room': (('Carton and play clearances',
                'Provide packed dimensions, measured carry route and marked play and service zones.'),
               ('Assembly and startup',
                'Itemize staging, assembly, leveling, function tests and removal of packaging.'),
               ('Acceptance and repeat visits',
                'Name the person testing each game, handling claims and approving callback costs.')),
 'new-construction': (('Builder room release',
                       'Provide written room-ready, delivery and occupancy milestones and name who '
                       'confirms each one.'),
                      ('Finished measurements',
                       'Confirm actual finished openings and the route before releasing orders.'),
                      ('Delay and acceptance',
                       'Price storage, redelivery and repeat labor and name who accepts each completed '
                       'room.')),
 'a-frame': (('Loft route and furniture fit',
              'Provide dated stair and overhead measurements, carton dimensions and installer approval.'),
             ('Crew hours and split delivery',
              'State fixed inclusions or crew-hour rates, return trip cost and approval cap.'),
             ('Loft installation acceptance',
              'Provide installed placement photos, measured clearance and an owner and date for any '
              'correction.')),
 'historic-home': (('Retained finish protection',
                    'Document existing floor, trim and wall condition and approve the handling plan.'),
                   ('Attachments and leveling',
                    'Identify approved methods and separately quote any specialist or trade work.'),
                   ('Damage claims and sign-off',
                    'Provide before-and-after photos, reporting deadlines and written repair '
                    'responsibility.')),
 'mountain-cabin': (('Vehicle and winter route',
                     'Obtain carrier approval for vehicle, approach and turnaround and name the weather '
                     'decision owner.'),
                    ('Transfer and weather hold',
                     'Provide the receiving location, custody record, storage rates and redelivery '
                     'fees.'),
                    ('Cabin room release',
                     'Confirm access and staged cartons and name the person accepting rooms or booking a '
                     'return visit.')),
 'pet-friendly': (('Care method and parts',
                   'Confirm approved care instructions, spare part IDs, current availability and lead '
                   'times.'),
                  ('Service and reimbursement terms',
                   'Document disclosed rental use, written warranty terms and who pays freight and '
                   'labor.'),
                  ('Reset-ready acceptance',
                   'Demonstrate cover removal and refitting and document where the spare set is '
                   'stored.')),
 'outdoor-kitchen': (('Equipment and qualified trade scope',
                      'Record exact model numbers, quote exclusions and the person responsible for each '
                      'trade.'),
                     ('Exposure and service access',
                      'Provide manufacturer restrictions and installer confirmation that service access '
                      'is available.'),
                     ('Installed handoff',
                      'Request commissioning and applicable sign-off, care documents and a dated '
                      'open-item list.')),
 'duplex': (('Room list by unit',
             'Label goods, receiving zones and exceptions by unit and list shared inventory separately.'),
            ('Shared and staggered costs',
             'Separate shared costs, storage and repeat visit charges for staged installation.'),
            ('Separate unit acceptance',
             'Record what each unit needs before opening, including shared items and open claims.'))}


def worksheet_download(decision, scenario, priorities):
    output = StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(["Review item", "Evidence to request", "Source or quote", "Owner", "Due date", "Decision or follow-up"])
    writer.writerow([decision.title, decision.inputs, "", "", "", ""])
    writer.writerow(["Property records", scenario.evidence, "", "", "", ""])
    for item in priorities:
        writer.writerow([item.capitalize(), "", "", "", "", ""])
    writer.writerow(["Scenario to test", scenario.complication, "", "", "", ""])
    if decision.slug == "furnishing-quote":
        for label, detail in FURNISHING_QUOTE_FIELDS:
            writer.writerow([label, detail, "", "", "", ""])
        for label, detail in FURNISHING_QUOTE_EVIDENCE.get(scenario.slug, ()):
            writer.writerow([label, detail, "", "", "", ""])
    writer.writerow(["Before committing", decision.deliverable, "", "", "", ""])
    data_url = "data:text/csv;charset=utf-8," + quote(output.getvalue(), safe="")
    filename = f"{decision.slug}-{scenario.slug}.csv"
    return f'<a class="action" href="{data_url}" download="{filename}">Download this worksheet (CSV)</a>'


def article(decision, scenario, next_decision, next_scenario, reference, notes):
    heading = title(decision, scenario)
    meta = f"Use this worksheet to compare {decision.title.lower()} for {scenario.description}. Review {scenario.priorities} and record what changes your decision."
    meta = EDITORIAL_DESCRIPTIONS.get(route(decision, scenario), meta)
    other = [
        link(route(next_decision, scenario), title(next_decision, scenario)) if scenario.slug in ORIGINAL_SCENARIO_SLUGS else link(HUB + '#decision-worksheets', HUB_LABEL),
        link(route(decision, next_scenario), title(decision, next_scenario)),
        link(reference, decision.title + " guide"),
    ]
    if decision.slug == "design-cost":
        if scenario.slug not in ORIGINAL_SCENARIO_SLUGS:
            other.append(link(
                f"/{SECTION}/furnishing-quote-{scenario.slug}/",
                "Compare furnishing quotes for " + scenario.description,
            ))
        other.append(link(
            "/faq/pricing/",
            "See an itemized Airbnb interior design cost example",
        ))
        other.append(link(
            "/resources/guides/landed-furnishing-cost/",
            "Calculate installed furnishing costs, including owner-paid work",
        ))
        other.append(link(
            "/tools/design-budget-calculator/",
            "Estimate a furniture and housewares budget before requesting quotes",
        ))
    if decision.slug == "furnishing-quote":
        other.append(link(
            f"/{SECTION}/design-cost-{scenario.slug}/",
            "Review the design and furnishing budget for " + scenario.description,
        ))
        other.append(link(
            "/resources/guides/quote-scope-comparison/#itemized-quote-matrix",
            "Compare two itemized furnishing bids",
        ))
        other.append(link(
            "/contact.html#furnishing-quote-before-closing",
            "Request an itemized quote for your property",
        ))
    if decision.slug == "designer-scope" and scenario.slug == "lake-house":
        other.append(link("/blog/lake-house-airbnb-interior-design.html", "Lake-house Airbnb interior design guide"))
    if decision.slug == "design-cost" and scenario.slug == "lake-house":
        other.append(link("/blog/lake-house-airbnb-interior-design.html", "Lake-house materials and room layout planning"))
    if decision.slug == "design-cost" and scenario.slug == "beach-house":
        other.append(link("/blog/beach-house-airbnb-interior-design.html", "Beach-house materials and room layout planning"))
    if decision.slug == "design-cost" and scenario.slug == "a-frame":
        other.append(link(
            "/blog/a-frame-airbnb-interior-design.html#a-frame-installed-furnishing-budget",
            "Measurements to take before pricing A-frame furniture",
        ))
    priorities = scenario.priorities.rsplit(" and ", 1)[0].split(", ", 1) + [scenario.priorities.rsplit(" and ", 1)[-1]]
    checks = "".join(f"<li>{html.escape(item.capitalize())}</li>" for item in priorities)
    response, review = notes
    if decision.slug == "procurement":
        response = {
            "lake-house": "Have the receiver separate wet-entry hardware from the bedroom deliveries. If the drying bench is backordered, measure the temporary storage footprint with the owner and label the planned replacement on the receiving list. Confirm whether the installer can add it on a routine return trip.",
            "ski-condo": "Check the shared loading schedule before splitting the boot storage order across vendors. If one carrier cannot meet the booked window, ask whether a local receiver can accept and consolidate both shipments. Compare that fee with another elevator booking and crew visit.",
            "beach-house": "Request the product care instructions before accepting outdoor cushions for a property exposed to sand and salt. If the wrong covers ship, record their SKU, photograph the labels and confirm the exchange before discarding cartons. Stage the indoor order separately so setup can continue.",
            "urban-condo": "Measure the sofa carton, lift opening and turning space before authorizing dispatch. If the one-piece sofa cannot clear the route, ask the supplier for both a modular replacement and the cost to cancel the original order. Reserve the dock only when the carton count and carrier arrival window are confirmed.",
            "a-frame": "Hold the loft bed order until the installer checks the stair turn and ceiling clearance using packed and assembled dimensions. If the headboard will not fit, ask whether a flat-packed frame can be assembled in the loft. Mark the revised assembly location on the purchase order.",
            "tiny-home": "Have the receiver verify the convertible sofa model and its open dimensions before the carton goes to the property. If the delivered version blocks the sleeping route, photograph the model label and ask the vendor to exchange it before assembly. Use the measured floor plan to approve the replacement.",
            "barn-conversion": "Separate bulky acoustic furnishings from the chair shipments on the receiving sheet. If the rug that anchors the dining area is late, confirm whether the table can be safely moved later and what the extra labor would cost. Leave the affected room open on the install checklist until it can be finished.",
            "canal-home": "Inspect the finish and care label on the waterfront seating before signing off on the order. If the supplier sends a different frame finish, compare its maintenance instructions with the approved specification and ask for a replacement date. Keep the disputed items separate from the furniture cleared for installation.",
            "new-construction": "Ask the builder for a written release date for each room. If the truck arrives before the finished floors can take delivery, get the warehouse holding charge and a new dispatch date in writing. Compare those costs with rescheduling the supplier before the order leaves. Tell the installer which rooms are released and who can accept the shipment.",
            "suburban-home": "Match the packing list to the garage staging plan before delivery. If the dining table arrives with a crushed corner, photograph it and ask the supplier for a claim number and replacement date. Keep that item out of the installer’s completed count. Confirm whether the installer can finish the other rooms on the first visit and get a separate quote for the return.",
        }.get(scenario.slug, response)
    if decision.slug == "furnishing-quote":
        response = {
            "lake-house": "Ask both bidders to price the same entry setup, including a washable mat, a place to hang wet towels, and storage sized for the equipment guests bring inside. If a $14,000 proposal omits a separately quoted $600 entry setup, compare its $14,600 total with the other bid only after checking both cover delivery and installation. The numbers are illustrative.",
            "ski-condo": "Give both bidders the same boot and jacket count, the building’s delivery rules, and the dates the unit is available. Ask each to price a boot-storage layout that keeps the entry route clear. Separate any building protection charge, off-site receiving fee or return-visit charge if furnishings must arrive in more than one delivery slot.",
            "urban-condo": "Send both bidders the complete delivery route, including the freight elevator door and the turn into the unit. Ask for the sofa’s boxed dimensions and a split-piece fallback. If a quote assumes standard delivery, ask who books the elevator and pays for a missed slot, failed delivery or replacement order.",
            "barn-conversion": "Have both bidders identify which sleeping areas share a wall or open connection with the gathering room. Ask them to price the same furniture placement and any soft furnishings in both bids. If the proposed fix needs building work, carry the separately quoted trade cost and schedule in the comparison before approving the furnishings.",
        }.get(scenario.slug, response)
    e = html.escape
    quote_rows = ""
    if decision.slug == "furnishing-quote":
        quote_rows = "\n".join(
            f'<tr><th scope="row">{e(label)}</th><td>{e(detail)}</td></tr>'
            for label, detail in FURNISHING_QUOTE_FIELDS
        )
    breadcrumb = json.dumps({
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": BRAND, "item": ORIGIN + "/"},
            {"@type": "ListItem", "position": 2, "name": HUB_LABEL, "item": ORIGIN + HUB},
            {"@type": "ListItem", "position": 3, "name": heading, "item": ORIGIN + route(decision, scenario)},
        ],
    }).replace("<", "\\u003c")
    editorial = ""
    revision_schema = ""
    worksheet_route = route(decision, scenario)
    if worksheet_route in EDITORIAL_REVISIONS:
        filename, modified = EDITORIAL_REVISIONS[worksheet_route]
        fragment = Path(__file__).resolve().parent.parent / "content" / filename
        editorial = fragment.read_text(encoding="utf-8")
        if worksheet_route in WORKSHEET_PAIR_REVISIONS:
            modified = WORKSHEET_PAIR_REVIEW_DATE
        revision = json.dumps({
            "@context": "https://schema.org", "@type": "WebPage",
            "url": ORIGIN + worksheet_route, "name": heading,
            "dateModified": modified,
        })
        revision_schema = f'<script type="application/ld+json">{revision}</script>'
    counterpart = WORKSHEET_PAIR_REVISIONS.get(worksheet_route)
    if counterpart:
        counterpart_route, counterpart_label = counterpart
        href = f'href="{counterpart_route}"'
        if href not in editorial and not any(href in item for item in other):
            other.insert(0, link(counterpart_route, counterpart_label + scenario.description))
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(EDITORIAL_TITLES.get(worksheet_route, heading))} | {BRAND}</title>
  <meta name="description" content="{e(meta, quote=True)}">
  <link rel="canonical" href="{ORIGIN}{route(decision, scenario)}">
  <script type="application/ld+json">{breadcrumb}</script>{revision_schema}
  <link rel="stylesheet" href="{STYLESHEET}">
  <style>
    .worksheet {{max-width: 52rem; margin: auto; padding: clamp(1rem, 4vw, 3rem); color: #1e2e2a; background: #fff; line-height: 1.65}}
    .worksheet h1 {{font-size: clamp(2rem, 5vw, 3.25rem); line-height: 1.12; margin: 1.25rem 0}}
    .worksheet h2 {{font-size: 1.4rem; margin: 1.75rem 0 .65rem}}
    .worksheet a {{color:#205745; text-decoration: underline}}
    .worksheet table {{width: 100%; border-collapse: collapse; overflow-wrap: anywhere}}
    .worksheet th,.worksheet td {{padding: .55rem; border: 1px solid #bacac4; text-align: left; vertical-align: top}}
    .worksheet .action {{display:inline-block; padding:.65rem .9rem; background:#e9f3ef; margin-top:.7rem}}
  </style>
</head>
<body>
<main class="worksheet" id="main">
  <nav aria-label="Breadcrumb">{link("/", BRAND)} · {link(HUB + "#decision-worksheets", HUB_LABEL)}</nav>
  <article>
    <h1>{e(heading)}</h1>
    <p>Start with {e(decision.inputs)}. For {e(scenario.description)}, bring the following records to the comparison so the decision reflects the actual property rather than a generic brief.</p>
    <p><strong>Property evidence to gather:</strong> {e(scenario.evidence)}.</p>
    <h2>What to check at this property</h2>
    <ul>{checks}</ul>
    <p>{e(decision.method)}</p>
    <h2>Work through this example before committing</h2>
    <p>Suppose {e(scenario.complication)}. Identify which part of {e(decision.title.lower())} changes first, who can verify the impact and when you need their answer. Compare three responses: proceed with documented conditions, revise the scope or schedule, or pause until you have the missing evidence.</p>
    <p>{e(response)}</p>
    <p><strong>Before you proceed:</strong> {e(review)}</p>
    {editorial}
    <h2>Record your decision</h2>
    <table>
      <thead><tr><th scope="col">Record</th><th scope="col">What to capture</th></tr></thead>
      <tbody>
        <tr><th scope="row">Evidence</th><td>{e(scenario.evidence.capitalize())}. Add the date, source and the question each record answers.</td></tr>
        {quote_rows}
        <tr><th scope="row">Open issue</th><td>Record the affected room, unit or operating period, the person checking it and the deadline.</td></tr>
        <tr><th scope="row">Decision</th><td>Complete {e(decision.deliverable)}. Add the reason for proceeding, revising or pausing.</td></tr>
      </tbody>
    </table>
    <p>{worksheet_download(decision, scenario, priorities)}</p>
    <p class="action">{link(CTA, CTA_LABEL)}</p>
    <h2>Related guides and worksheets</h2>
    <ul>{"".join(f"<li>{item}</li>" for item in other)}</ul>
  </article>
</main>
</body>
</html>
"""


def add_hub(output, decisions, scenarios):
    groups = []
    for decision in decisions:
        links = "".join(
            f"<li>{link(route(decision, scenario), title(decision, scenario))}</li>"
            for scenario in scenarios
            if scenario.slug in ORIGINAL_SCENARIO_SLUGS or route(decision, scenario).split('/')[-2] in READY_WORKSHEETS
        )
        groups.append(f"<details><summary>{html.escape(decision.title)}</summary><ul>{links}</ul></details>")
    block = (
        START + '<section class="section" id="decision-worksheets"><div class="wrap" style="max-width:52rem;margin:auto;padding:1.5rem">'
        f"<h2>{HUB_LABEL}</h2><p>Pick the decision you’re making and the property type you’re working with. "
        "Each worksheet identifies the evidence to collect, a scenario to work through and what to record before you commit.</p>"
        + "".join(groups) + "</div></section>" + END
    )
    target = output / HUB.lstrip("/") / "index.html"
    existing = target.read_text()
    if START in existing:
        before, tail = existing.split(START, 1)
        _, after = tail.split(END, 1)
        updated = before + block + after
    else:
        close_main = existing.rfind("</main>")
        if close_main == -1:
            raise ValueError(f"No main element in {target}")
        updated = existing[:close_main] + block + existing[close_main:]
    target.write_text(updated)


def add_reference_links(output, decision, scenarios, reference):
    if reference == HUB:
        return
    target = output / reference.lstrip("/")
    if target.is_dir():
        target /= "index.html"
    existing = target.read_text()
    start = f"<!-- worksheet-links:{decision.slug}:start -->"
    end = f"<!-- worksheet-links:{decision.slug}:end -->"
    items = "".join(f"<li>{link(route(decision, scenario), title(decision, scenario))}</li>" for scenario in scenarios)
    block = (
        start + '<section class="section" style="max-width:52rem;margin:auto;padding:1.5rem">'
        f'<h2 id="{decision.slug}-worksheets">{html.escape(decision.title)} worksheets by property type</h2>'
        f"<details><summary>Browse property-specific worksheets</summary><ul>{items}</ul></details></section>" + end
    )
    if start in existing:
        before, rest = existing.split(start, 1)
        _, after = rest.split(end, 1)
        updated = before + block + after
    else:
        marker = "</main>" if "</main>" in existing else "</body>"
        index = existing.rindex(marker)
        updated = existing[:index] + block + existing[index:]
    target.write_text(updated)


def tag(name):
    return f"{{{NS}}}{name}"


def add_sitemap(output, urls):
    main = output / "sitemap.xml"
    tree = ET.parse(main)
    root = tree.getroot()
    if root.tag == tag("sitemapindex"):
        filename = "sitemap-decision-worksheets.xml"
        sitemap_url = f"{ORIGIN}/{filename}"
        if not any(node.text == sitemap_url for node in root.iter(tag("loc"))):
            ET.SubElement(ET.SubElement(root, tag("sitemap")), tag("loc")).text = sitemap_url
        tree.write(main, encoding="utf-8", xml_declaration=True)
        root = ET.Element(tag("urlset"))
        tree = ET.ElementTree(root)
        target = output / filename
    elif root.tag == tag("urlset"):
        target = main
    else:
        raise ValueError(f"Unexpected sitemap format in {main}")
    revised_urls = {
        ORIGIN + f"/{SECTION}/procurement-{slug}/"
        for slug in ("new-construction", "suburban-home", "lake-house", "ski-condo", "beach-house", "urban-condo", "a-frame", "tiny-home", "barn-conversion", "canal-home")
    }
    revised_dates = {url: "2026-11-28" for url in revised_urls}
    revised_dates.update({ORIGIN + path: date for path, (_, date) in EDITORIAL_REVISIONS.items()})
    revised_dates.update({ORIGIN + path: WORKSHEET_PAIR_REVIEW_DATE for path in WORKSHEET_PAIR_REVISIONS})
    entries = {node.findtext(tag("loc")): node for node in root.findall(tag("url"))}
    for url in urls:
        entry = entries.get(url)
        if entry is None:
            entry = ET.SubElement(root, tag("url"))
            ET.SubElement(entry, tag("loc")).text = url
            entries[url] = entry
        modified = revised_dates.get(url)
        if modified:
            lastmod = entry.find(tag("lastmod"))
            if lastmod is None:
                lastmod = ET.SubElement(entry, tag("lastmod"))
            lastmod.text = modified
    tree.write(target, encoding="utf-8", xml_declaration=True)


def main(output):
    scenarios = records(SCENARIOS, Scenario)
    decisions = records(DECISIONS, Decision)
    additional = records(ADDITIONAL_SCENARIOS, Scenario)
    all_scenarios = scenarios + additional
    urls = []
    for index, decision in enumerate(decisions):
        published = scenarios + [item for item in additional if route(decision, item).split('/')[-2] in READY_WORKSHEETS]
        for position, scenario in enumerate(published):
            path = route(decision, scenario)
            target = output / path.lstrip("/") / "index.html"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(article(
                decision, scenario,
                decisions[(index + 1) % len(decisions)] if position < len(scenarios) else decision,
                published[(position + 1) % len(published)],
                REFERENCES[index],
                DECISION_NOTES[index],
            ))
            urls.append(ORIGIN + path)
    if len(urls) != 250 + len(READY_WORKSHEETS) or len(set(urls)) != len(urls):
        raise ValueError("Unexpected worksheet count or duplicate route")
    for decision, reference in zip(decisions, REFERENCES):
        related = scenarios + [item for item in additional if route(decision, item).split('/')[-2] in READY_WORKSHEETS]
        add_reference_links(output, decision, related, reference)
    add_hub(output, decisions, all_scenarios)
    add_sitemap(output, urls)
    print(f"Published {len(urls)} {BRAND} decision worksheets")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
