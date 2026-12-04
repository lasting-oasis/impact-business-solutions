"""Catalog content for the Impact Business Solutions page.

Names, prices and IDs follow the Service Guide Template (1-78, M1-M12, B1-B7).
Problem and deliverable wording follows the service catalog in Drive.
"""

AS_OF = "December 3, 2026"

AREAS = [
    ("website", "Website", "Your site and everything built into it."),
    ("brand-and-print", "Brand and print", "How you look, on screen and on paper."),
    ("local-visibility", "Local visibility", "How customers find and choose you."),
    ("sales", "Sales", "Catching leads and getting paid."),
    ("operations", "Operations", "How the work gets done and written down."),
    ("books", "Books", "The money, from cleanup to year end."),
    ("automation", "Automation", "Work you stop doing by hand."),
    ("ai-systems", "AI systems", "AI that knows your business and works alongside your team."),
]

# Areas shown on a page of their own instead of on the Services page: area -> (page id, line under the page title)
OWN_PAGES = {
    "ai-systems": ("ai", "An assistant that knows how you work, agents that take on routine jobs, and one place to see it all. Each service builds on the ones before it, so they're listed in the order to do them."),
}

# (id, area, name, low, high, unit, problem, what you get)
ONE_TIME = [
    (1, "website", "Website development (3 to 5 pages)", 250, 500, "", "No website?", "A live, mobile-ready site with a contact form and basic SEO."),
    (2, "website", "Redesign", 200, 400, "", "Outdated website?", "A refreshed design, updated content and a speed check."),
    (3, "website", "Booking integration", 100, 200, "", "No online booking?", "A booking page with calendar sync and confirmations."),
    (4, "website", "Speed and fix-up", 100, 200, "", "Slow or broken site?", "Faster loading, fixed links and forms, and a speed report."),
    (5, "website", "Domain and email setup", 50, 100, "", "No domain or branded email?", "Your own domain and branded email, with DNS set."),
    (6, "website", "Mobile optimization", 100, 200, "", "Site breaks on phones?", "A mobile-friendly layout, tested on 3 devices."),
    (7, "website", "Simple online store (up to 20 products)", 400, 800, "", "No way to sell online?", "A store with payments, shipping and tax set up."),
    (8, "website", "Landing page", 100, 250, "", "One service or promo needs its own page?", "One page with a form and tracking."),
    (9, "website", "Analytics setup", 75, 150, "", "No idea who visits?", "Tracking installed and a monthly report template."),
    (10, "website", "SSL, backups and updates", 50, 100, "", "A “Not secure” warning?", "HTTPS, automatic backups and updates."),
    (11, "website", "On-page SEO basics", 150, 300, "", "Not showing up for your own name?", "Titles, descriptions and headings fixed, and your sitemap submitted."),
    (12, "website", "Accessibility check", 100, 250, "", "Site hard to use for people with disabilities?", "Alt text, contrast and keyboard fixes, with a report."),
    (13, "website", "Copywriting (3 to 5 pages)", 150, 400, "", "Weak website copy?", "Page copy, headlines and calls to action."),
    (14, "website", "Custom graphics and icons", 100, 200, "", "Website images all stock?", "10–15 branded graphics."),
    (15, "website", "FAQ chatbot or AI assistant", 150, 350, "", "Same questions all day?", "A bot trained on your FAQs, live on your site or Facebook, with a hand-off to a person."),
    (16, "website", "Feedback survey", 75, 150, "", "Don't know why customers leave?", "A survey, a QR code and a one-page summary."),

    (17, "brand-and-print", "Logo and brand kit", 150, 400, "", "Weak or no branding?", "Logo files, colors, fonts and a usage guide."),
    (18, "brand-and-print", "Print collateral", 50, 150, "per piece", "No print materials?", "Print-ready cards, flyers, menus and door hangers."),
    (19, "brand-and-print", "Menu or service sheet design", 75, 200, "", "Menu or price list looks dated?", "New print and web versions."),
    (20, "brand-and-print", "Signage design", 100, 250, "", "Signage or vehicle graphics outdated?", "Print-ready files. Printing is separate."),
    (21, "brand-and-print", "Event kit", 100, 250, "", "Nothing to hand out at events?", "A banner, a flyer and a QR sign-up card."),
    (22, "brand-and-print", "Phone-based photo and video shoot", 150, 300, "", "No photos of your business?", "20–30 edited photos and 3–5 short clips."),

    (23, "local-visibility", "Google Business Profile optimization", 100, 200, "", "Poor Google visibility?", "A complete profile with services, a photo set and your first 4 posts."),
    (24, "local-visibility", "Listing cleanup", 150, 300, "", "Wrong info across directories?", "Matching name, address, phone and hours on 10–20 listings."),
    (25, "local-visibility", "Review system", 100, 200, "", "Few or no reviews?", "A QR card, follow-up scripts and response templates."),
    (26, "local-visibility", "Local SEO package", 200, 500, "", "Not ranking in the local map results?", "Citations, two location or service pages and a monthly rank check."),
    (27, "local-visibility", "Social profile setup (2 to 3 platforms)", 100, 250, "", "No social media presence?", "Profiles, bios, covers and 10 starter posts."),
    (28, "local-visibility", "Email marketing setup", 150, 300, "", "No email list?", "A signup form, a welcome email and one branded template."),
    (29, "local-visibility", "Google or Meta ads setup", 150, 300, "setup", "No ads, or ads wasting money?", "A campaign built with targeting and tracking. Ad spend is separate."),
    (30, "local-visibility", "Local partnership outreach", 100, 200, "", "No referral sources?", "10–20 complementary businesses contacted with a co-promotion offer."),
    (31, "local-visibility", "Promo kit", 100, 250, "", "Nobody knows about your event or launch?", "A flyer, 5 posts, one email and one Google post."),
    (32, "local-visibility", "Testimonial and case study pack", 100, 250, "", "Testimonials never captured?", "3 testimonials and one case study page, from 3 customer interviews."),

    (33, "sales", "CRM setup", 150, 300, "", "Leads slip through the cracks?", "Pipeline stages, your contacts imported and 3 follow-up templates."),
    (34, "sales", "Customer database", 100, 200, "", "No customer list?", "A clean, tagged contact list."),
    (35, "sales", "Auto-reply and chatbot setup", 100, 250, "", "Slow replies to inquiries?", "Instant replies on your site, Facebook, Instagram and Google, plus an FAQ bot."),
    (36, "sales", "Missed-call text-back", 100, 200, "", "Missed calls go nowhere?", "An automatic text to missed callers with your booking link."),
    (37, "sales", "Quote and estimate templates", 100, 200, "", "Quotes take days?", "A branded quote, a price sheet and e-signature."),
    (38, "sales", "Service menu and pricing page", 100, 250, "", "Services and prices unclear?", "A clear menu with prices and a call to action."),
    (39, "sales", "Follow-up sequence", 100, 200, "", "Follow-up never happens?", "A 3–5 message sequence for open quotes and past customers."),
    (40, "sales", "Loyalty or referral program", 100, 250, "", "Customers don't come back?", "Program rules, cards or codes, and a launch post."),
    (41, "sales", "Payment setup", 100, 200, "", "No way to pay online?", "Payment links, invoicing and a paired card reader."),

    (42, "operations", "SOP documentation (3 to 5 processes)", 150, 400, "", "No written processes?", "Step-by-step procedures with screenshots."),
    (43, "operations", "Employee handbook and onboarding kit", 250, 500, "", "New hires take weeks to train?", "A handbook, an onboarding checklist and a training outline. Attorney review recommended."),
    (44, "operations", "Staff scheduling setup", 100, 200, "", "Scheduling chaos?", "A schedule template, shift swaps and a time clock."),
    (45, "operations", "Contract and intake templates", 100, 250, "", "No contracts?", "A service agreement, an intake form and a cancellation policy. Attorney review recommended."),
    (46, "operations", "Invoice and estimate system", 75, 150, "", "Messy invoicing?", "Branded templates, automatic reminders and payment links."),
    (47, "operations", "Cloud file organization", 100, 200, "", "Files everywhere?", "A folder structure, naming rules and permissions."),
    (48, "operations", "Inbox and team communication setup", 75, 150, "", "Email overload?", "Filters, labels, canned replies and team channels."),
    (49, "operations", "Task and project board", 100, 200, "", "Owner does everything?", "A board with recurring tasks and an owner for each."),
    (50, "operations", "Inventory tracker", 150, 300, "", "Inventory tracked by memory?", "A tracker with reorder alerts."),
    (51, "operations", "Vendor and pricing list", 75, 150, "", "No vendor records?", "Vendor contacts, terms and a price comparison."),
    (52, "operations", "Compliance calendar", 75, 150, "", "Deadlines and renewals missed?", "A calendar of renewals and filings, with reminders."),

    (53, "books", "Bookkeeping cleanup (1 to 3 months)", 150, 400, "", "Disorganized records?", "Categorized transactions, reconciled accounts and a clean file. Each month of backlog past 3 adds $100–$150."),
    (54, "books", "Account separation", 75, 150, "", "Personal and business spending mixed?", "A separation plan, a chart of accounts and spending rules."),
    (55, "books", "Budget and cash-flow sheet", 150, 300, "", "No budget or forecast?", "A 12-month budget, a cash-flow forecast and a scenario tab."),
    (56, "books", "Pricing and margin analysis", 150, 300, "", "Prices may not be profitable?", "Cost per job, a margin table and a new price list."),
    (57, "books", "Receivables cleanup", 100, 200, "", "Unpaid invoices piling up?", "An aging report, a reminder sequence and collection scripts."),
    (58, "books", "Receipt digitization", 100, 200, "", "Receipts in a shoebox?", "Receipts scanned, matched and stored."),
    (59, "books", "Payroll setup", 150, 300, "", "Paying staff by hand?", "A payroll provider configured, employees onboarded and the first run supervised."),
    (60, "books", "Sales tax setup", 100, 200, "", "Sales tax confusion?", "Tax rates configured and a filing calendar."),
    (61, "books", "Year-end records package", 200, 500, "", "Tax-time panic?", "The year categorized, a 1099 vendor list and a package ready for your CPA."),

    (62, "automation", "Automation audit", 100, 200, "", "Don't know what to automate?", "Your top 10 tasks, with hours saved, cost and priority for each."),
    (63, "automation", "Workflow automation (2 to 3 automations)", 150, 500, "", "Too much manual admin work?", "Live automations, such as form to CRM to email, with documentation."),
    (64, "automation", "Reminder automation", 100, 200, "", "Appointment reminders sent by hand?", "Reminders 24 hours and 2 hours before, plus a no-show follow-up."),
    (65, "automation", "Email templates and AI drafting kit", 100, 200, "", "Repetitive emails?", "10–15 templates, prompts and a 30-minute training."),
    (66, "automation", "App integration", 150, 300, "", "Data retyped between apps?", "Two systems synced and tested, such as Square to QuickBooks."),
    (67, "automation", "Automated dashboard", 200, 400, "", "Reports built by hand?", "A live dashboard of sales, leads and reviews."),
    (68, "automation", "Review-response automation", 100, 200, "", "Reviews never answered?", "Alerts plus drafted replies that you approve before they post."),
    (69, "automation", "AI content pipeline", 150, 300, "", "Social posts take hours?", "A prompt pack, templates and a one-month queue."),
    (70, "automation", "AI phone answering setup", 150, 300, "setup", "Phone rings constantly?", "Call answering with FAQs and a booking hand-off. The tool's subscription is separate."),
    (71, "automation", "Document automation", 150, 300, "", "Documents filled in by hand?", "Quotes, contracts and intake documents generated from a form."),

    (72, "ai-systems", "AI assistant configuration", 150, 300, "", "Paying for AI but barely using it?", "Your chosen AI assistant set up with your business details, custom instructions and 10 saved prompts, plus a 30-minute training. The tool's subscription is separate."),
    (73, "ai-systems", "Business knowledge engineering", 200, 500, "", "AI gives generic answers about your business?", "Your procedures, prices, policies and FAQs organized into one knowledge base your AI tools can use, with a guide to keeping it current."),
    (74, "ai-systems", "Automated Discord development", 250, 500, "", "No single place to run the business from?", "A private Discord command center: a channel for each kind of job, a job board, a bot with your commands and a guide for your team. Hosting is separate."),
    (75, "ai-systems", "Multichannel integration", 200, 400, "", "Messages scattered across calls, email, texts and DMs?", "Calls, emails, texts and messages from supported social platforms routed into one inbox or your command center, tested on each channel."),
    (76, "ai-systems", "AI agent development", 250, 500, "", "Need help but not ready to hire?", "Up to 2 specialized agents, such as a quote writer or a follow-up agent, built on your knowledge base and tested on real examples."),
    (77, "ai-systems", "AI environment deployment", 400, 800, "", "AI tools that don't work together?", "Your agents installed on one always-on system that shares your knowledge base, passes work between agents and reports to your command center. Hardware or hosting is separate."),
    (78, "ai-systems", "AI security and permissions", 150, 300, "", "Not sure what your AI can see or do?", "Each agent limited to the accounts and actions it needs, approval steps for anything sensitive, an activity log and a one-page permission map."),
]

# One-time services that build on others: they are listed after what they need (key -> the keys it builds on)
ONE_BUILDS = {
    73: ["72"],
    75: ["74"],
    76: ["72", "73"],
    77: ["74", "75", "76"],
    78: ["76", "77"],
}

# (id, area, name, low, high, problem, what you get each month, builds on)
MONTHLY = [
    (1, "website", "Website care", 50, 150, "", "Updates, backups, security, an uptime check and 1 hour of edits.", ["1", "10"]),
    (2, "website", "SEO blog posts", 200, 400, "No articles or blog?", "4 posts a month of 600–1,000 words, with images.", ["1"]),
    (3, "local-visibility", "Google visibility", 100, 200, "", "4 profile posts, review responses, a photo refresh and a ranking check.", ["23"]),
    (4, "local-visibility", "Social media lite", 150, 300, "Inconsistent posting?", "12 posts, scheduling and basic engagement.", ["27"]),
    (5, "local-visibility", "Social media standard", 300, 600, "", "20 posts, 2 short videos, engagement and a monthly report.", ["27"]),
    (6, "local-visibility", "Short-form video editing", 200, 500, "No video content?", "8–12 edited clips a month from your raw footage.", ["22"]),
    (7, "local-visibility", "Email marketing", 100, 250, "", "2 campaigns, list cleanup and a report.", ["28"]),
    (8, "local-visibility", "Performance report", 75, 150, "", "One page covering your site, Google, social and leads, plus a 15-minute call.", ["9"]),
    (9, "operations", "Admin block", 250, 400, "", "10 hours of admin tasks.", []),
    (10, "books", "Bookkeeping", 150, 400, "No idea where the money goes?", "Books categorized and reconciled, with a P&L and balance sheet.", ["53"]),
    (11, "books", "Financial review call", 75, 150, "Reports never read?", "A 30-minute call and a one-page summary with 3 actions.", ["M10"]),
    (12, "automation", "Automation care", 100, 200, "", "Your automations monitored and fixed, plus 1 new automation.", ["63", "71"]),
]

# The order relay (a Cloudflare Worker). Empty until it is deployed; the order form stays hidden while empty.
RELAY_URL = "https://ibs-relay.blueoceanlegacies.workers.dev"
# Where buyers' tracker links point, so they work from any copy of the page
SITE_URL = "https://lasting-oasis.github.io/impact-business-solutions/"
# Google sign-in: the Web OAuth client ID (public). Empty hides the Google button.
GOOGLE_CLIENT_ID = ""

# Monthly plans page: the monthly services grouped by the job they do (title, line under it, monthly IDs)
PLAN_GOALS = [
    ("Stay easy to find", "Your website kept up to date and your Google profile kept active.", [1, 3, 2, 8]),
    ("Keep customers hearing from you", "Posts, videos and emails that go out every month. Social lite and standard are two sizes of the same plan.", [4, 5, 6, 7]),
    ("Know your numbers", "Books done every month, and someone to explain what they mean.", [10, 11]),
    ("Get hours back", "Admin and automations handled, so the busywork isn't yours.", [9, 12]),
]

# (id, name, low, high, separate low, separate high, monthly?, parts, pitch)
BUNDLES = [
    (2, "Get Found", 400, 750, 450, 900, False, ["1", "23", "25"],
     "Your website, Google profile and review system together: the three things that decide whether a customer searching nearby finds you and trusts you."),
    (3, "Get Booked", 250, 500, 300, 600, False, ["3", "36", "64"],
     "Online booking, missed-call text-back and reminders together, so fewer requests get lost between first contact and the appointment."),
    (4, "Get Organized", 275, 600, 325, 750, False, ["53", "46", "47"],
     "Clean books, a proper invoice system and organized files: the back-office base everything else builds on."),
    (5, "Launch Kit (new business)", 550, 1200, 650, 1450, False, ["5", "1", "17", "23", "27"],
     "For a new business: your domain and email, website, logo and brand kit, Google profile and social profiles in one package."),
    (6, "Monthly Growth", 250, 550, 300, 650, True, ["M1", "M3", "M4"],
     "Website care, Google visibility and Social media lite for one monthly price, to keep you visible all year."),
    (7, "Back Office", 200, 450, 225, 550, True, ["M10", "M11"],
     "Bookkeeping plus the Financial review call, so each month the numbers are done and someone explains what to do with them."),
]

TURNKEY = {
    "id": 1,
    "name": "Turnkey",
    "low": 8280, "high": 20070,
    "sep_low": 10350, "sep_high": 22300,
    "pitch": "Everything at once: every one-time service that fits your business, as one package priced 10–20% below the parts. Services that don't fit are left out and taken off the price.",
}

# (label on the chip, search it runs)
STARTERS = [
    ("No website", "no website"),
    ("Receipts in a shoebox", "receipts"),
    ("Missed calls", "missed calls"),
    ("Owner does everything", "owner does everything"),
    ("Few or no reviews", "reviews"),
    ("Quotes take days", "quotes"),
    ("Unpaid invoices", "unpaid invoices"),
    ("Scheduling chaos", "scheduling"),
]

# A catalog published from the operations sheet replaces the lists above (same IDs; names, prices and wording).
import catalog_in  # noqa: E402

# Where each entry stands, for the ones customers must be told about. "in_development": we take interest, not orders,
# and promise no price or date. Entries not listed here are sold as usual. Internal statuses never reach this page.
STATUS = {**{str(n): "in_development" for n in range(72, 79)}, "B1": "in_development"}

FROM_SHEET = catalog_in.apply(globals())
