var $ = function(id){return document.getElementById(id);};

/* ===== PLANNERS DATA =====
   To publish a planner, fill these fields for it:
     img:    cover image path, e.g. "/images/products/daily-ritual.jpg"
     video:  YouTube EMBED url, e.g. "https://www.youtube.com/embed/VIDEOID"  (leave "" for none)
     buyUrl: Lemon Squeezy checkout link, e.g. "https://nexaly.lemonsqueezy.com/buy/xxxx"
     url:    dedicated product page, e.g. "/planners/offline-ai-business-copilot/" (card links there instead of the quick modal)
   Leave img/video/buyUrl as "" and a styled placeholder is shown until you add them. */
var products = [
  {
    "title": "ConsignClear OS — Consignment Inventory & Payout Manager",
    "cat": "Business Operating Systems",
    "desc": "Track consignors, agreements, consigned inventory, fees, commission splits, refund adjustments and payouts in a private offline browser app.",
    "price": 4.99,
    "img": "/images/products/consignclear-os.webp",
    "thumb": "/images/products/thumbs/consignclear-os-v3.webp?v=20260928g",
    "video": "",
    "buyUrl": "https://buy.polar.sh/polar_cl_D85h1GBWaERI0fcegEhl8vY6snPNJmMpzA5Yp1Nvl1Y",
    "url": "/planners/consignclear-os/",
    "m1": "#E9E8DB",
    "m2": "#D6E9E4"
  },
  {
    "title": "Business Runway & Burn Rate OS — Offline Cash Runway Planner",
    "cat": "Business Operating Systems",
    "desc": "Forecast business cash runway, analyze burn and compare hiring or funding scenarios in a private offline app.",
    "price": 4.99,
    "img": "/images/products/business-runway-burn-rate-os.jpg?v=actual-os-1",
    "thumb": "/images/products/thumbs/business-runway-burn-rate-os.webp?v=20260928e",
    "video": "",
    "buyUrl": "https://buy.polar.sh/polar_cl_WG9ImbQPceF0e6KWEm83HYsNNqPQSVwzRHDsM4PlH0h",
    "url": "/planners/business-runway-burn-rate-os/",
    "m1": "#E9E3F6",
    "m2": "#D5C8EB"
  },
  {
    "title": "CashFlow 13 OS — Offline 13-Week Cash Flow Planner",
    "cat": "Business Operating Systems",
    "desc": "Plan weekly cash balances, receipts and payments with scenarios and cash alerts in a private offline app.",
    "price": 4.99,
    "img": "/images/products/cashflow-13-os.jpg?v=real-os-1",
    "thumb": "/images/products/thumbs/cashflow-13-os.webp?v=20260928e",
    "video": "",
    "buyUrl": "https://buy.polar.sh/polar_cl_5vct596bmMLA34N3zbTtCvRcfxeBnZjQuyMtk06IJFN",
    "url": "/planners/cashflow-13-os/",
    "m1": "#DCEFEB",
    "m2": "#CDE8E3"
  },
  {
    "title": "ADHD Digital Planner for Adults",
    "cat": "Digital Planners",
    "desc": "Plan your day with a brain dump, top-three tasks, time blocks and routines. Try this offline ADHD digital planner for adults. One-time $4.99.",
    "price": 4.99,
    "img": "/images/products/adhd-digital-planner.png",
    "thumb": "/images/products/thumbs/adhd-digital-planner.webp?v=20260928b",
    "fit": "contain",
    "video": "",
    "buyUrl": "",
    "url": "/planners/adhd-digital-planner/",
    "m1": "#EEEAFB",
    "m2": "#DCE8F8"
  },
  {
    "title": "Contribution Margin & Product Mix Planner",
    "cat": "Digital Planners",
    "desc": "Calculate contribution margin and break-even, compare pricing scenarios, and plan a product mix around limited capacity. Try the interactive demo.",
    "price": 4.99,
    "img": "/images/products/contribution-margin-and-product-mix-planner/feature.jpg",
    "thumb": "/images/products/contribution-margin-and-product-mix-planner/feature-thumb.webp",
    "video": "",
    "buyUrl": "https://buy.polar.sh/polar_cl_U9imgpiCVWX1uuWITaOh2Z8mO8lLMqNllNLuM2BApW7",
    "url": "/planners/contribution-margin-and-product-mix-planner/",
    "m1": "#ebdff1",
    "m2": "#cce6db"
  },
  {
    "title": "Owner Pay Planner — Owner Draw & Profit Distribution",
    "cat": "Digital Planners",
    "desc": "Plan owner draws, protect cash reserves and compare profit distributions in an offline HTML planner.",
    "price": 4.99,
    "img": "/images/products/owner-pay-planner/feature.jpg",
    "thumb": "/images/products/owner-pay-planner/feature-thumb.webp",
    "video": "",
    "buyUrl": "https://buy.polar.sh/polar_cl_7Kj6pyzi2GgCa95dWpONlSL5keK507atQcAP42i8cJx",
    "url": "/planners/owner-pay-and-draw-planner/",
    "m1": "#E9E3F6",
    "m2": "#D5C8EB"
  },
  {
    "title": "Agency Client Profitability & Capacity OS",
    "cat": "Business Operating Systems",
    "desc": "Track client margin, loaded delivery costs, team capacity, retainers and project fees in a private offline browser app.",
    "price": 4.99,
    "img": "/images/products/agency-client-profitability-capacity-os.jpg?v=real-os-1",
    "thumb": "/images/products/thumbs/agency-client-profitability-capacity-os.webp?v=20260928e",
    "video": "",
    "buyUrl": "https://buy.polar.sh/polar_cl_Gx4ApkU4koLJbuvusojMVSmyfOqqEjTGkkRe90TV0KR",
    "url": "/planners/agency-client-profitability-capacity-os/",
    "m1": "#ECE9F8",
    "m2": "#DCE9DA"
  },
  {
    "title": "RenewGuard OS — Offline Contract Renewal Operating System",
    "cat": "Business Operating Systems",
    "desc": "Track vendor contracts, renewal dates, cancellation notice windows and annualized costs in a private offline app. Review commitments before they roll over.",
    "price": 4.99,
    "img": "/images/products/renewguard-os.jpg",
    "thumb": "/images/products/thumbs/renewguard-os.jpg?v=20260928g",
    "video": "",
    "buyUrl": "https://buy.polar.sh/polar_cl_qd5d2QXy5emSRzevZRavrLuRUK16vH12H716s19rF6S",
    "url": "/planners/renewguard-os/",
    "m1": "#E6EFF2",
    "m2": "#D7E7EE"
  },
  {
    "title": "Client Capacity & Revenue Planner — Team Workload & Utilization",
    "cat": "Digital Planners",
    "desc": "Plan billable hours, spot overbooked weeks and estimate client slots and revenue. Test hiring and pricing scenarios in the live demo.",
    "price": 4.99,
    "img": "/images/products/client-capacity-and-revenue-planner/feature.jpg",
    "thumb": "/images/products/client-capacity-and-revenue-planner/feature-thumb.webp",
    "video": "",
    "buyUrl": "https://buy.polar.sh/polar_cl_jpZU67Dy1J3INclC4aZmJUCHVPqbAhwq59EGk4K8m6S",
    "url": "/planners/client-capacity-and-revenue-planner/",
    "m1": "#e3efe5",
    "m2": "#c5ded0"
  },
  {
    "title": "AR Risk & Collections OS — Accounts Receivable Planner",
    "cat": "Digital Planners",
    "desc": "Track invoice aging, prioritize collections, record promises to pay and forecast expected receipts in an offline accounts receivable planner.",
    "price": 4.99,
    "img": "/images/products/accounts-receivable-risk-and-collections-os/feature.jpg",
    "thumb": "/images/products/accounts-receivable-risk-and-collections-os/feature-thumb.webp",
    "video": "",
    "buyUrl": "https://buy.polar.sh/polar_cl_otjNasxRxhT14I6GwqmmCrDYjvCJ9qCTv1JFp1z2pa9",
    "url": "/planners/accounts-receivable-risk-and-collections-os/",
    "m1": "#EEE5ED",
    "m2": "#D9C5D5"
  },
  {
    "title": "CalibraTrack OS — Calibration & Instrument Service Manager",
    "cat": "Business Operating Systems",
    "desc": "Track calibration due dates, certificate references, out-of-tolerance actions, service work, downtime and vendor performance in a private offline browser app.",
    "price": 4.99,
    "img": "/images/products/calibratrack-os.webp",
    "thumb": "/images/products/thumbs/calibratrack-os-v3.webp?v=20260928g",
    "video": "",
    "buyUrl": "https://buy.polar.sh/polar_cl_Mkgrb6HYsSJ7vkQXD6d6kKrhaE4lL235OxATJ0QWGGM",
    "url": "/planners/calibratrack-os/",
    "m1": "#EFE4D9",
    "m2": "#E8D1BE"
  },
  {
    "title": "RepairBench OS — Small Engine Repair Shop Manager",
    "cat": "Business Operating Systems",
    "desc": "Run a small engine repair shop from one private offline system. Manage work orders, repair jobs, customers, machines, parts inventory, reorder needs, invoices, payments, profit and branded business reports with no account or subscription.",
    "price": 4.99,
    "img": "/images/products/repairbench-os.jpg",
    "thumb": "/images/products/thumbs/repairbench-os.webp?v=20260928d",
    "video": "",
    "buyUrl": "",
    "url": "/planners/repairbench-os/",
    "m1": "#D7E8E0",
    "m2": "#CFE3DA"
  },
  {
    "title": "AI Student Planner — Offline Study Planner, Assignment Tracker & Exam Planner",
    "cat": "Digital Planners",
    "desc": "Plan school or college in one private offline study system with 16 connected modules for timetables, subjects, assignments, exams, revision, goals, habits, focus sessions, notes, grades, analytics and a built-in AI assistant.",
    "price": 4.99,
    "img": "/images/products/ai-student-planner.jpg",
    "thumb": "/images/products/thumbs/ai-student-planner.webp?v=20260928g",
    "video": "",
    "buyUrl": "",
    "url": "/planners/ai-student-planner/",
    "m1": "#E6E6FB",
    "m2": "#DCE4F7"
  },
  {
    "title": "Digital Homeschool Planner for Multiple Children",
    "cat": "Digital Planners",
    "desc": "Plan lessons, attendance and grades for multiple children in an offline homeschool planner app. Try the demo. One-time $4.99; no subscription.",
    "price": 4.99,
    "img": "/images/products/digital-homeschool-planner.jpg",
    "thumb": "/images/products/thumbs/digital-homeschool-planner.webp?v=20260928g",
    "video": "",
    "buyUrl": "",
    "url": "/planners/digital-homeschool-planner/",
    "m1": "#DDE8F5",
    "m2": "#D5E5F0"
  },
  {
    "title": "Boutique Business Planner — Orders, Inventory, Pricing & Profit Dashboard",
    "cat": "Digital Planners",
    "desc": "Manage a boutique or small product business with connected tools for products, pricing, inventory, orders, sales, customers, income, expenses, profit, marketing, goals, notes and key dates in one private browser-based planner.",
    "price": 4.99,
    "img": "/images/products/boutique-business-planner.png",
    "thumb": "/images/products/thumbs/boutique-business-planner.webp?v=20260928c",
    "fit": "contain",
    "video": "",
    "buyUrl": "",
    "url": "/planners/boutique-business-planner/",
    "m1": "#F8E6EE",
    "m2": "#E6F1EC"
  },
  {
    "title": "2026–2028 Small Business Planner — Goals, Tasks, Habits & Finance Tracker",
    "cat": "Digital Planners",
    "desc": "Plan and manage a small business across 2026, 2027 and 2028 with calendars, goals, tasks, Kanban projects, habits, bills, finance, orders, inventory, suppliers, advertising ROAS, returns, profit and loss, reports and live analytics.",
    "price": 4.99,
    "img": "/images/products/small-business-planner-2026-2028.png",
    "thumb": "/images/products/thumbs/small-business-planner-2026-2028.webp?v=20260928b",
    "fit": "contain",
    "video": "",
    "buyUrl": "",
    "url": "/planners/small-business-planner-2026-2028/",
    "m1": "#EDE8F8",
    "m2": "#E2ECF8"
  },
  {
    "title": "Caregiver Planner for Aging Parents — Family Care, Medications & Appointments",
    "cat": "Digital Planners",
    "desc": "Coordinate family care for aging parents with 24 connected modules for care plans, routines, medications, appointments, care teams, tasks, calendars, daily logs, expenses, transportation, emergency information, family handoffs, documents and printable reports.",
    "price": 4.99,
    "img": "/images/products/caregiver-planner-aging-parents.png",
    "thumb": "/images/products/thumbs/caregiver-planner-aging-parents.webp?v=20260928d",
    "fit": "contain",
    "video": "",
    "buyUrl": "",
    "url": "/planners/caregiver-planner-aging-parents/",
    "m1": "#E6F1EE",
    "m2": "#E9E5F5"
  },
  {
    "title": "Offline Inventory & Procurement Planner — Standalone HTML Business System",
    "cat": "Business Operating Systems",
    "desc": "Control inventory and procurement offline with products and SKUs, suppliers, warehouses, stock movements, adjustments, transfers, purchase requests, approvals, purchase orders, partial receiving, GRNs, low-stock alerts, reorder planning, invoices and reports.",
    "price": 4.99,
    "img": "/images/products/inventory-procurement-planner-v2.png",
    "thumb": "/images/products/thumbs/inventory-procurement-planner.webp?v=20260928d",
    "fit": "contain",
    "video": "",
    "buyUrl": "",
    "url": "/planners/inventory-procurement-planner/",
    "m1": "#E5EDF2",
    "m2": "#D8E5E8"
  },
  {
    "title": "OwnerOS Core: Ultimate Offline Inventory & E-Commerce Manager",
    "cat": "Business Operating Systems",
    "desc": "Run e-commerce operations from one private offline command center for products, inventory, orders, sales, contribution profit, marketing campaigns, ROAS, customers, suppliers, purchasing, goals, projects, tasks, decisions, SOPs and reports.",
    "price": 4.99,
    "img": "/images/products/owneros-core.jpg",
    "thumb": "/images/products/thumbs/owneros-core.webp?v=20260928c",
    "fit": "contain",
    "video": "",
    "buyUrl": "",
    "url": "/planners/owneros-core/",
    "m1": "#F1E7D9",
    "m2": "#E9DCCB"
  },
  {
    "title": "Batch & Lot Traceability Software for Small Makers | Offline Inventory, Production and Recall Manager",
    "cat": "Business Operating Systems",
    "desc": "Trace supplier lots through recipes, production batches, quality checks, finished inventory, customer orders and destinations. Run forward and backward traces, mock recalls, cost and yield analysis, and branded reports in a private offline system for small makers.",
    "price": 4.99,
    "img": "/images/products/batchtrace-os.png",
    "thumb": "/images/products/thumbs/batchtrace-os.webp?v=20260928f",
    "fit": "contain",
    "video": "",
    "buyUrl": "",
    "url": "/planners/batchtrace-os/",
    "m1": "#E8F0F4",
    "m2": "#DDE8EC"
  },
  {
    "title": "Content Marketing Planner — for Fashion & E-Commerce Brands",
    "cat": "Digital Planners",
    "desc": "Plan and measure content for fashion and e-commerce brands with 20 connected offline tools, including a visual calendar, Content Hub, Idea Bank, drops and campaigns, sales tracking, AI prompt library, link-in-bio planning and analytics.",
    "price": 4.99,
    "img": "/images/products/content-marketing-planner.jpg",
    "thumb": "/images/products/thumbs/content-marketing-planner.webp?v=20260928f",
    "video": "",
    "buyUrl": "",
    "url": "/planners/content-marketing-planner/",
    "m1": "#F7E4EF",
    "m2": "#F3D9E5"
  },
  {
    "title": "VendorPulse OS — Offline Supplier Management, Purchase Orders & Landed Cost",
    "cat": "Business Operating Systems",
    "desc": "Manage suppliers, materials, quote comparisons, true landed cost, purchase orders, deposits, partial deliveries, backorders, rejects, quality, supplier invoices, payments and scorecards in a private offline purchasing system.",
    "price": 4.99,
    "img": "/images/products/vendorpulse-os.png",
    "thumb": "/images/products/thumbs/vendorpulse-os.webp?v=20260928f",
    "video": "",
    "buyUrl": "",
    "url": "/planners/vendorpulse-os/",
    "m1": "#DFF3E9",
    "m2": "#CBE9DA"
  },
  {
    "title": "Sales Management System — Offline Inventory, Orders & Profit Dashboard",
    "cat": "Business Operating Systems",
    "desc": "Manage sales, FIFO inventory, orders, purchases, suppliers, returns, expenses, cash, customer balances, invoices, profit and loss, advertising ROAS, CRM, employees, payroll, commissions and tasks in one private offline business system.",
    "price": 4.99,
    "img": "/images/products/sales-management-system.png",
    "thumb": "/images/products/thumbs/sales-management-system.webp?v=20260928f",
    "fit": "contain",
    "video": "",
    "buyUrl": "",
    "url": "/planners/sales-management-system/",
    "m1": "#111827",
    "m2": "#171D32"
  },
  {
    "title": "RentFlow OS — Offline Equipment Rental Manager",
    "cat": "Business Operating Systems",
    "desc": "Run an equipment, party or event rental business offline with booking and availability tracking, deposits, returns, maintenance schedules, double-booking risk checks, quote-to-profit workflows and asset profitability insights.",
    "price": 4.99,
    "img": "/images/products/rentflow-os.jpg?v=2",
    "thumb": "/images/products/thumbs/rentflow-os.webp?v=20260928e",
    "video": "",
    "buyUrl": "",
    "url": "/planners/rentflow-os/",
    "m1": "#DCE7E5",
    "m2": "#CFE0DA"
  },
  {
    "title": "Offline AI Business Copilot",
    "cat": "Business Operating Systems",
    "desc": "Use a private offline business dashboard to monitor sales, cash, net position, overdue invoices, marketing ROAS and CAC, a 13-week cash outlook and business goals, then create structured decision briefs with the built-in offline AI copilot.",
    "price": 4.99,
    "img": "/images/products/offline-ai-business-copilot.jpg?v=2",
    "thumb": "/images/products/thumbs/offline-ai-business-copilot.webp?v=20260928e",
    "video": "",
    "buyUrl": "",
    "url": "/planners/offline-ai-business-copilot/",
    "m1": "#EDE6D4",
    "m2": "#DCE5D5"
  },
  {
    "title": "SaaS Expense Audit OS",
    "desc": "Track software subscriptions, unused seats, renewal deadlines and SaaS budgets in an offline planner. Try the sample workspace before checkout opens.",
    "price": 4.99,
    "img": "/images/products/saas-expense-audit-os/feature.webp",
    "url": "/planners/saas-expense-audit-os/",
    "cat": "Digital Planners",
    "video": "",
    "buyUrl": "",
    "m1": "#E5EDF2",
    "m2": "#D8E5E8"
  }
];
var posts = [
  {
    "url": "/journal/calibration-tracking-software/",
    "title": "Calibration Tracking Software for Small Shops and Labs: What to Use in 2027",
    "excerpt": "Calibration tracking software compared for small shops and labs: what to record, January 2027 prices, ISO 9001 basics, a due-date example and free options.",
    "img": "/images/journal/calibration-tracking-software-20270102.jpg",
    "alt": "Calibration register with torque wrench, caliper, pressure gauge and micrometer due dates, one marked overdue, next to a software comparison",
    "tag": "Planning Guides",
    "date": "Jan 2, 2027"
  },
  {
    "url": "/journal/catering-menu-planning-operating-costs/",
    "title": "Catering Menu Planning and Operating Costs: A 100-Guest Example",
    "excerpt": "Plan a catering menu and its costs: portions per guest, a 100-guest buffet costed line by line, monthly operating costs, equipment list and a free Excel sheet.",
    "img": "/images/journal/catering-menu-planning-operating-costs-20270101.jpg",
    "alt": "Catering buffet menu for 100 guests costed line by line beside a monthly operating cost table",
    "tag": "Planning Guides",
    "date": "Jan 1, 2027"
  },
  {
    "url": "/journal/batch-manufacturing-software-small-business/",
    "title": "Batch Manufacturing Software for Small Business: What You Need and What It Costs",
    "excerpt": "Batch manufacturing software for small makers compared: lot tracking, recalls, FDA records and prices for MRPeasy, Stocksmith, inFlow, Katana and a free log.",
    "img": "/images/journal/batch-manufacturing-software-small-business-20261231.jpg",
    "alt": "Batch record linking supplier material lots to a production batch and customer shipments, beside a software price comparison",
    "tag": "Planning Guides",
    "date": "Dec 31, 2026"
  },
  {
    "url": "/journal/consignment-software-by-store-type/",
    "title": "Consignment Software by Store Type: What Each Shop Needs",
    "excerpt": "Consignment software features by shop type: clothing boutiques, bakeries, jewelers on memo, pop-ups, online stores and antique malls, plus a payout example.",
    "img": "/images/journal/consignment-software-by-store-type-20261230.jpg",
    "alt": "Table matching consignment store types such as boutique, bakery, jeweler and pop-up to the software features each one needs",
    "tag": "Planning Guides",
    "date": "Dec 30, 2026"
  },
  {
    "url": "/journal/homeschool-co-op-management/",
    "title": "Homeschool Co-op Management: Enrollment, Tuition, Schedules and Volunteers",
    "excerpt": "How to run a homeschool co-op: enrollment, class schedules, tuition and fees, volunteers, co-op software vs spreadsheets, plus a free Excel tracker.",
    "img": "/images/journal/homeschool-co-op-management-20261230.jpg",
    "alt": "Homeschool co-op class schedule grid with rooms and time blocks next to a family fee balance",
    "tag": "Planning Guides",
    "date": "Dec 30, 2026"
  },
  {
    "url": "/journal/laundromat-profit-and-loss-statement/",
    "title": "Laundromat Profit and Loss Statement: How Much a Laundromat Makes a Month",
    "excerpt": "Laundromat profit and loss statement: every revenue and expense line, a full monthly P&L example, what stores make, and how to check a seller's P&L.",
    "img": "/images/journal/laundromat-profit-and-loss-statement-20261230.jpg",
    "alt": "Monthly laundromat profit and loss statement with washer and dryer income, utilities, rent and labor, and owner earnings",
    "tag": "Planning Guides",
    "date": "Dec 30, 2026"
  },
  {
    "url": "/journal/compare-software-quotes/",
    "title": "How to Compare Software Quotes: Contracts, Overages and Add-Ons",
    "excerpt": "Compare software quotes on 3-year cost: base price, overages, add-ons, setup fees and renewals, with a worked example and a free Excel template.",
    "img": "/images/journal/compare-software-quotes-20261230.jpg",
    "alt": "Three software quotes compared by 3-year total cost, showing the cheapest headline price is not the cheapest overall",
    "tag": "Planning Guides",
    "date": "Dec 30, 2026"
  },
  {
    "url": "/journal/sales-tracking-system-small-business/",
    "title": "Sales Tracking System for Small Business: What to Monitor and How",
    "excerpt": "How to set up a sales tracking and monitoring system for a small business: the numbers to watch, tools compared, a worked week of sales and a free Excel template.",
    "img": "/images/journal/sales-tracking-system-small-business-20261229.jpg",
    "alt": "Sales tracking summary showing one week of sales by channel and product with gross margin for a small shop",
    "tag": "Planning Guides",
    "date": "Dec 29, 2026"
  },
  {
    "url": "/journal/best-digital-planner-for-adhd-adults/",
    "title": "Best Digital Planner for ADHD Adults: Free and Paid Apps Compared",
    "excerpt": "Best digital planners for ADHD adults compared: Tiimo, Structured, Todoist, Goblin Tools, Sunsama, Motion and an offline one-time option, with prices and which fits which struggle.",
    "img": "/images/journal/best-digital-planner-for-adhd-adults-20261228.jpg",
    "alt": "Table matching ADHD struggles such as time blindness and overplanning to planner features like a visual timeline and task breakdown",
    "tag": "Planning Guides",
    "date": "Dec 28, 2026"
  },
  {
    "url": "/journal/catering-pricing-per-person/",
    "title": "Catering Pricing per Person: How to Price a Menu (With Example)",
    "excerpt": "How to price catering per person: the cost-plus formula, a worked buffet example, how to cost a menu, 2026 price ranges by service style and what to put in a quote.",
    "img": "/images/journal/catering-pricing-per-person-20261227.jpg",
    "alt": "Catering price per guest worked out line by line for a buffet for 80, with typical prices for drop-off, buffet, plated and food truck service",
    "tag": "Planning Guides",
    "date": "Dec 27, 2026"
  },
  {
    "url": "/journal/chore-chart-for-adults/",
    "title": "Chore Chart for Adults: A Free Printable and a Fair Way to Split Chores",
    "excerpt": "Free printable chore chart for adults, roommates and couples, with chore lists by frequency, a minutes-based fair split worksheet and a filled example for a two-person home.",
    "img": "/images/journal/chore-chart-for-adults-20261222.jpg",
    "alt": "Weekly chore chart for adults with names, daily tick boxes and minutes per chore for a two-person home",
    "tag": "Planning Guides",
    "date": "Dec 22, 2026"
  },
  {
    "url": "/journal/lot-number-format-examples/",
    "title": "Lot Number Format: 8 Examples and How to Create Your Own",
    "excerpt": "Lot number format examples for small makers and food, cosmetic and supplement brands: date codes, Julian codes, product plus date plus sequence, and the rules that keep them traceable.",
    "img": "/images/journal/lot-number-format-examples-20261222.jpg",
    "alt": "Product labels showing different lot number formats such as 270115-01 and CND-27015-A with a Julian date chart",
    "tag": "Planning Guides",
    "date": "Updated Dec 23, 2026"
  },
  {
    "url": "/journal/yard-sale-pricing-guide/",
    "title": "Yard Sale Pricing Guide: What to Charge for 15 Common Items",
    "excerpt": "Yard sale pricing guide with a price chart for 15 common items, the 10 to 30 percent rule, how to price fast, haggling and end-of-day discounts, plus free printable price signs.",
    "img": "/images/journal/yard-sale-pricing-guide-20261222.jpg",
    "alt": "Yard sale table with clothes, books and kitchenware labeled with colored price stickers and a printed price chart",
    "tag": "Planning Guides",
    "date": "Dec 22, 2026"
  },
  {
    "url": "/journal/brain-dump-template/",
    "title": "Brain Dump: How to Do One (Free Printable Template)",
    "excerpt": "How to do a brain dump in 10 minutes, then sort it into four boxes so it turns into next steps. Free printable brain dump template with capture, sort and example pages.",
    "img": "/images/journal/brain-dump-template-20261220.jpg",
    "alt": "Brain dump template: scattered sticky notes sorted into do this week, schedule later, ask or delegate, and park or let go boxes",
    "tag": "Planning Guides",
    "date": "Dec 20, 2026"
  },
  {
    "url": "/journal/how-to-use-a-planner/",
    "title": "How to Use a Planner: A Simple Routine That Sticks",
    "excerpt": "How to use a planner in three layers (monthly, weekly, daily) with three short habits that take under an hour a week. Includes a 7-day starter plan and fixes for common problems.",
    "img": "/images/journal/how-to-use-a-planner-20261220.jpg",
    "alt": "Three planner layers: monthly page, weekly spread and daily page, each with how often and how long to use it",
    "tag": "Planning Guides",
    "date": "Dec 20, 2026"
  },
  {
    "url": "/journal/monthly-reset-routine-checklist/",
    "title": "Monthly Reset Routine: A Free Checklist for a 1-Hour Reset",
    "excerpt": "A monthly reset routine in 5 steps and about 55 minutes: look back, money, calendar, priorities and space. Free printable checklist with a filled January example.",
    "img": "/images/journal/monthly-reset-routine-checklist-20261220.jpg",
    "alt": "Monthly reset checklist for January 2027 with look back, money, calendar, priorities and space sections ticked off",
    "tag": "Planning Guides",
    "date": "Dec 20, 2026"
  },
  {
    "url": "/journal/planner-ideas-what-to-put-in-a-planner/",
    "title": "Planner Ideas: 80 Things to Put in Your Planner (and Where)",
    "excerpt": "80 practical planner ideas grouped into 8 sections, from bill dates and meal plans to habit trackers and reflection prompts, with the page each one belongs on.",
    "img": "/images/journal/planner-ideas-20261220.jpg",
    "alt": "Eight planner idea sections with counts: calendar, money, home, health, work, goals, lists and reflection",
    "tag": "Planning Guides",
    "date": "Dec 20, 2026"
  },
  {
    "url": "/journal/monthly-planner-2027/",
    "title": "2027 Monthly Planner: Free Printable PDF with US Holidays",
    "excerpt": "Free 2027 monthly planner PDF: 12 dated months with Sunday or Monday start, a year-at-a-glance page and US federal holidays marked, plus a worked January setup.",
    "img": "/images/journal/monthly-planner-2027-cover-20261210.jpg",
    "alt": "Free 2027 monthly planner cover showing a dated January 2027 page with New Year's Day and MLK Jr. Day marked, beside mini calendars for February to December with US federal holidays shaded",
    "tag": "Planning Guides",
    "date": "Updated Dec 22, 2026"
  },
  {
    "url": "/journal/weekly-planner-2027/",
    "title": "2027 Weekly Planner: Free Printable PDF, All 53 Weeks Dated",
    "excerpt": "Free 2027 weekly planner PDF with 53 dated weeks, Sunday-to-Saturday or Monday start with ISO week numbers, top-3 outcomes, review boxes and US holidays.",
    "img": "/images/journal/weekly-planner-2027-cover-20261210.jpg",
    "alt": "Free 2027 weekly planner cover showing the dated week of January 3 to 9, 2027 with time blocks, top 3 outcomes and a 53-week strip with holiday weeks marked",
    "tag": "Planning Guides",
    "date": "Updated Dec 22, 2026"
  },
  {
    "url": "/journal/personal-mission-statement-examples/",
    "title": "30 Personal Mission Statement Examples for Work and Life",
    "excerpt": "Read 30 personal mission statement examples for work, leaders, students and life. Then write your own with three fill-in templates and a one-week test.",
    "img": "/images/journal/personal-mission-statement-examples-20261206.webp",
    "alt": "Hands drafting a statement in a notebook",
    "tag": "Planning Guides",
    "date": "Updated Dec 27, 2026"
  },
  {
    "url": "/journal/measurable-goal-setting-examples/",
    "title": "SMART Goal and Measurable Outcome Examples for Work and Study",
    "excerpt": "SMART goal and measurable outcome examples for students, employees and small businesses, each with a baseline, target, deadline and weekly check, plus a free worksheet.",
    "img": "/images/journal/measurable-goal-setting-examples-20261205.webp",
    "alt": "Hand marking progress in a paper checklist",
    "tag": "Planning Guides",
    "date": "Updated Dec 26, 2026"
  },
  {
    "url": "/journal/planner-format-comparison/",
    "title": "Planner Format Comparison for 2027: Paper, PDF or Digital",
    "excerpt": "Compare paper, printable PDF and digital planners for 2027, and daily, weekly and monthly pages. Includes a table by routine, a one-week test and a checklist.",
    "img": "/images/journal/planner-format-comparison-20261205.webp",
    "alt": "Paper planner, tablet and laptop side by side",
    "tag": "Planning Guides",
    "date": "Updated Dec 27, 2026"
  },
  {
    "url": "/journal/customer-acquisition-plan-example/",
    "title": "Customer Acquisition Plan Example for a Small Business",
    "excerpt": "Compare two customer acquisition channels using the same lead definition, spend window, conversion rate and delivery capacity.",
    "img": "/images/journal/customer-acquisition-plan-example-20261204.webp",
    "alt": "Owner comparing two groups of customer inquiry cards",
    "tag": "Planning Guides",
    "date": "Updated Dec 27, 2026"
  },
  {
    "url": "/journal/revenue-growth-plan-example/",
    "title": "Revenue Growth Plan Example with a Price and Volume Bridge",
    "excerpt": "Build a revenue growth plan from a measured baseline. Reconcile price and volume effects and check delivery capacity with a worked example.",
    "img": "/images/journal/revenue-growth-plan-example-20261204.webp",
    "alt": "Owner comparing invoices and order quantities with a calculator",
    "tag": "Planning Guides",
    "date": "Updated Dec 27, 2026"
  },
  {
    "url": "/journal/cornell-notes-example/",
    "title": "Cornell Notes Example: Filled Biology Notes and Recall Cues",
    "excerpt": "See a filled Cornell notes page for diffusion and osmosis. Turn class notes into testable cues, check your answers and write a short summary.",
    "img": "/images/journal/cornell-notes-example-20261203.webp",
    "alt": "Illustrated Cornell notes example with a recall cue and a model answer about osmosis",
    "tag": "Planning Guides",
    "date": "Updated Dec 27, 2026"
  },
  {
    "url": "/journal/memorization-review-schedule-example/",
    "title": "Memorization Review Schedule: A 7-Day Spaced Practice Example",
    "excerpt": "Plan four short recall sessions across seven days. Use a worked example to track missed answers and decide what to review next.",
    "img": "/images/journal/memorization-review-schedule-example-20261203.webp",
    "alt": "Illustrated seven-day review plan with recall on days 1, 2, 4 and 7",
    "tag": "Planning Guides",
    "date": "Updated Dec 27, 2026"
  },
  {
    "url": "/journal/procrastination-task-start-plan/",
    "title": "Procrastination Task Start Plan: A Five-Minute Worked Example",
    "excerpt": "Turn a task you keep postponing into one visible first action, a short work block and a written restart point. Includes a filled assignment example.",
    "img": "/images/journal/procrastination-task-start-plan-20261203.webp",
    "alt": "Illustrated five-minute task-start checklist showing a first action and a restart cue",
    "tag": "Planning Guides",
    "date": "Updated Dec 27, 2026"
  },
  {
    "url": "/journal/accounts-receivable-aging-report-example/",
    "title": "Accounts Receivable Aging Report Example",
    "excerpt": "Free AR aging report example in Excel: a filled accounts receivable aging sample with current, 1-30, 31-60, 61-90 and 90+ day buckets and a customer summary.",
    "img": "/assets/img/logo-light.png",
    "alt": "Nexaly Planner",
    "tag": "Planning Guides",
    "date": "Updated Dec 31, 2026"
  },
  {
    "url": "/journal/business-plan-executive-summary-example/",
    "title": "Business Plan Executive Summary Example: Write a Clear One-Page Case",
    "excerpt": "See a filled business plan executive summary, then check that its funding ask, evidence and capacity assumptions match the full plan.",
    "img": "/images/journal/business-plan-executive-summary-example-20261119.webp",
    "alt": "Business Plan Executive Summary Example: Write a Clear One-Page Case — conceptual planning scene",
    "tag": "Planning Guides",
    "date": "Updated Dec 26, 2026"
  },
  {
    "url": "/journal/business-plan-market-analysis/",
    "title": "Business Plan Market Analysis: Buyers, Competitors and a Worked Example",
    "excerpt": "Build a business plan market analysis from buyer interviews, comparable competitor quotes and a measured sales test. Includes a worked example.",
    "img": "/images/journal/business-plan-market-analysis-20261119.webp",
    "alt": "Business Plan Market Analysis: Buyers, Competitors and a Worked Example — conceptual planning scene",
    "tag": "Planning Guides",
    "date": "Updated Dec 31, 2026"
  },
  {
    "url": "/journal/business-plan-software-comparison/",
    "title": "Business Plan Software Comparison: Forecasting, Exports and Practical Fit",
    "excerpt": "Compare business plan software by forecast controls, export usability, offline access and assumption transparency using a repeatable trial scenario.",
    "img": "/images/journal/business-plan-software-comparison-20261119.webp",
    "alt": "Business Plan Software Comparison: Forecasting, Exports and Practical Fit — conceptual planning scene",
    "tag": "Planning Guides",
    "date": "Updated Dec 26, 2026"
  },
  {
    "url": "/journal/catering-business-plan/",
    "title": "Catering Business Plan: Template, Full Sample and 50-Guest Event Example",
    "excerpt": "Free catering business plan template in Word and PDF, a filled sample plan, startup costs and a 12-month catering financial plan in Excel.",
    "img": "/images/journal/catering-business-plan-20261119.webp",
    "alt": "Catering Business Plan: Template, Full Sample and 50-Guest Event Example — conceptual planning scene",
    "tag": "Planning Guides",
    "date": "Updated Dec 24, 2026"
  },
  {
    "url": "/journal/marketing-agency-business-plan/",
    "title": "Marketing Agency Business Plan: Retainers, Delivery Hours and Cash",
    "excerpt": "Build an agency launch plan from scope, retainer hours, loaded delivery costs and collection timing, with an original capacity and downside example.",
    "img": "/images/journal/marketing-agency-business-plan-20261119.webp",
    "alt": "Marketing Agency Business Plan: Retainers, Delivery Hours and Cash — conceptual planning scene",
    "tag": "Planning Guides",
    "date": "Nov 19, 2026"
  },
  {
    "url": "/journal/restaurant-business-plan/",
    "title": "Restaurant Business Plan: Covers, Menu Costs and Cash Example",
    "excerpt": "Create a restaurant business plan using covers, average checks, staffing and a worked lunch-and-dinner scenario.",
    "img": "/images/journal/restaurant-business-plan-20261119.webp",
    "alt": "Restaurant Business Plan: Covers, Menu Costs and Cash Example — conceptual planning scene",
    "tag": "Planning Guides",
    "date": "Updated Dec 6, 2026"
  },
  {
    "url": "/journal/cost-of-goods-sold-example/",
    "title": "Cost of Goods Sold Formula: Inventory and COGS Worked Example",
    "excerpt": "Work through opening inventory, net purchases and closing stock to calculate COGS, gross profit and margin without double-counting purchases.",
    "img": "/images/journal/cost-of-goods-sold-example-feature-20261118-v2.webp",
    "alt": "Retailer checking product stock and purchase records in a sunlit stockroom",
    "tag": "Planning Guides",
    "date": "Updated Dec 9, 2026"
  },
  {
    "url": "/journal/laundromat-business-plan/",
    "title": "Laundromat Business Plan: Startup Costs, Profit and Cash Model",
    "excerpt": "How much it costs to start or buy a laundromat, monthly running costs and owner income, with sourced ranges and a machine-by-machine cash model you can reuse.",
    "img": "/images/journal/laundromat-business-plan-feature-20261118-v2.webp",
    "alt": "Laundromat owner planning beside washing machines, a clipboard and tablet",
    "tag": "Planning Guides",
    "date": "Updated Dec 11, 2026"
  },
  {
    "url": "/journal/nonprofit-dashboard-example/",
    "title": "Nonprofit Dashboard Example: Cash, Funding and Program Capacity",
    "excerpt": "Build a nonprofit board dashboard with clear cash restrictions, funding concentration, program capacity and decisions supported by an original worked example.",
    "img": "/images/journal/nonprofit-dashboard-example-feature-20261118-v2.webp",
    "alt": "Nonprofit coordinators reviewing programme and funding records at a laptop",
    "tag": "Planning Guides",
    "date": "Nov 18, 2026"
  },
  {
    "url": "/journal/operating-cash-flow-example/",
    "title": "Operating Cash Flow Formula: Direct and Indirect Examples",
    "excerpt": "Calculate operating cash flow using direct receipts and payments, then reconcile from profit with a transparent small-business example.",
    "img": "/images/journal/operating-cash-flow-example-feature-20261118-v2.webp",
    "alt": "Business owner reviewing customer receipts and supplier payments beside a calendar",
    "tag": "Planning Guides",
    "date": "Updated Dec 16, 2026"
  },
  {
    "url": "/journal/owner-draw-cash-planning/",
    "title": "Owner Draw Cash Planning: A Dated Withdrawal Example",
    "excerpt": "Plan a sole-owner withdrawal against dated cash commitments, collection risk and an explicit reserve without confusing drawings with profit or salary.",
    "img": "/images/journal/owner-draw-cash-planning-feature-20261118-v2.webp",
    "alt": "Solo business owner considering calendar dates and payment commitments",
    "tag": "Planning Guides",
    "date": "Nov 18, 2026"
  },
  {
    "url": "/journal/small-business-financial-statements/",
    "title": "Small Business Financial Statements: Three Reports, One Worked Example",
    "excerpt": "A small business financial statement example with a sample income statement, balance sheet and cash flow statement that reconcile, plus free templates to copy.",
    "img": "/images/journal/small-business-financial-statements-feature-20261118-v2.webp",
    "alt": "Small-business owner reviewing financial reports beside a laptop at a warm studio desk",
    "tag": "Planning Guides",
    "date": "Updated Dec 10, 2026"
  },
  {
    "url": "/journal/crm-dashboard-example/",
    "title": "CRM Dashboard Example: Pipeline, Win Rate and Delivery Capacity",
    "excerpt": "Build a CRM dashboard that separates open pipeline from closed win rate, labels assumed probabilities and checks onboarding capacity before you promise.",
    "img": "/images/journal/crm-dashboard-example-20261117.webp",
    "alt": "CRM Dashboard Example: Pipeline, Win Rate and Delivery Capacity — conceptual planning scene",
    "tag": "Planning Guides",
    "date": "Nov 17, 2026"
  },
  {
    "url": "/journal/dashboard-design-guide/",
    "title": "Dashboard Design Guide: Clear Metrics, Charts and Action Labels",
    "excerpt": "Design a readable dashboard with visible units, filters, accessible status labels and correctly averaged rates. Includes a weighted-percentage example.",
    "img": "/images/journal/dashboard-design-guide-20261117.webp",
    "alt": "Dashboard Design Guide: Clear Metrics, Charts and Action Labels — conceptual planning scene",
    "tag": "Planning Guides",
    "date": "Nov 17, 2026"
  },
  {
    "url": "/journal/executive-kpi-dashboard/",
    "title": "Executive KPI Dashboard: Cash, Capacity and Owner Decisions",
    "excerpt": "Create an executive KPI report that links cash, service and capacity exceptions to clear owners and decisions. Includes worked cash and margin examples.",
    "img": "/images/journal/executive-kpi-dashboard-20261117.webp",
    "alt": "Executive KPI Dashboard: Cash, Capacity and Owner Decisions — conceptual planning scene",
    "tag": "Planning Guides",
    "date": "Nov 17, 2026"
  },
  {
    "url": "/journal/hr-automation-guide/",
    "title": "HR Automation Guide: Onboarding Tasks, Approvals and Exceptions",
    "excerpt": "How to automate onboarding approvals in 5 steps: approval routing rules, deadlines, a decision record and exception handling, with a worked example.",
    "img": "/images/journal/hr-automation-guide-20261117.webp",
    "alt": "HR Automation Guide: Onboarding Tasks, Approvals and Exceptions — conceptual planning scene",
    "tag": "Planning Guides",
    "date": "Updated Dec 26, 2026"
  },
  {
    "url": "/journal/kpi-dashboard-guide/",
    "title": "KPI Dashboard Guide: Definitions, Examples and Reporting Clusters",
    "excerpt": "24 KPI formulas with worked examples, a free KPI scorecard and tracking template (Excel) and KPIs for employee performance, plus how to set up a KPI dashboard.",
    "img": "/images/journal/kpi-dashboard-guide-20261117.webp",
    "alt": "KPI Dashboard Guide: Definitions, Examples and Reporting Clusters — conceptual planning scene",
    "tag": "Planning Guides",
    "date": "Updated Dec 12, 2026"
  },
  {
    "url": "/journal/marketing-dashboard-example/",
    "title": "Marketing Dashboard Example: Leads, Acquisition Cost and Contribution",
    "excerpt": "Build a marketing dashboard that measures leads, acquisition cost and contribution for a defined customer cohort, and reconciles spend and refunds.",
    "img": "/images/journal/marketing-dashboard-example-20261117.webp",
    "alt": "Marketing Dashboard Example: Leads, Acquisition Cost and Contribution — conceptual planning scene",
    "tag": "Planning Guides",
    "date": "Nov 17, 2026"
  },
  {
    "url": "/journal/power-bi-dashboard-examples/",
    "title": "Power BI Dashboard Examples: Models, Totals and Review Tests",
    "excerpt": "Plan Power BI dashboard examples with the right record grain, a sales reconciliation, refresh checks and permissions. Learn dashboards vs reports.",
    "img": "/images/journal/power-bi-dashboard-examples-20261117.webp",
    "alt": "Power BI Dashboard Examples: Models, Totals and Review Tests — conceptual planning scene",
    "tag": "Planning Guides",
    "date": "Nov 17, 2026"
  },
  {
    "url": "/journal/seo-dashboard-guide/",
    "title": "SEO Dashboard Guide: Search Metrics, CTR and Review Actions",
    "excerpt": "Build a useful SEO dashboard with consistent Search Console filters, weighted CTR, page/query context and an original example where clicks rise while CTR falls.",
    "img": "/images/journal/seo-dashboard-guide-20261117.webp",
    "alt": "SEO Dashboard Guide: Search Metrics, CTR and Review Actions — conceptual planning scene",
    "tag": "Planning Guides",
    "date": "Nov 17, 2026"
  },
  {
    "url": "/journal/ai-content-tool-comparison/",
    "title": "AI Content Tool Comparison: Text, Design and Review Controls",
    "excerpt": "Choose an AI content tool by deliverable, source fidelity and review effort. Compare tool categories with a transparent fictional acceptance and cost example.",
    "img": "/images/journal/ai-content-tool-comparison-20261112.webp",
    "alt": "AI Content Tool Comparison: Text, Design and Review Controls — conceptual planning scene",
    "tag": "Planning Guides",
    "date": "Nov 12, 2026"
  },
  {
    "url": "/journal/ai-marketing-workflow-examples/",
    "title": "AI Marketing Workflow Examples: Brief, Draft, Review and Measure",
    "excerpt": "Use three bounded AI marketing workflows with source briefs, approval gates and a worked net-time example that includes fact-checking and rework.",
    "img": "/images/journal/ai-marketing-workflow-examples-20261112.webp",
    "alt": "AI Marketing Workflow Examples: Brief, Draft, Review and Measure — conceptual planning scene",
    "tag": "Planning Guides",
    "date": "Nov 12, 2026"
  },
  {
    "url": "/journal/ai-productivity-assistant-workflows/",
    "title": "AI Productivity Assistant Workflows: Summaries, Plans and Review",
    "excerpt": "Design an AI assistant workflow for meeting notes, task breakdown and research triage, with a net-time calculation and clear human approval boundaries.",
    "img": "/images/journal/ai-productivity-assistant-workflows-20261112.webp",
    "alt": "AI Productivity Assistant Workflows: Summaries, Plans and Review — conceptual planning scene",
    "tag": "Planning Guides",
    "date": "Nov 12, 2026"
  },
  {
    "url": "/journal/automation-tools-comparison/",
    "title": "Automation Tools Comparison: Zapier, Make and n8n by Workflow Fit",
    "excerpt": "Compare Zapier, Make and n8n using official documentation, billing-unit boundaries and a repeatable acceptance scenario instead of a universal winner.",
    "img": "/images/journal/automation-tools-comparison-20261112.webp",
    "alt": "Automation Tools Comparison: Zapier, Make and n8n by Workflow Fit — conceptual planning scene",
    "tag": "Planning Guides",
    "date": "Nov 12, 2026"
  },
  {
    "url": "/journal/crm-software-small-business/",
    "title": "CRM Software for Small Business: Compare Fit, Cost and Exit",
    "excerpt": "Compare HubSpot, Zoho CRM and Pipedrive with a common record-and-deal test, total seat-cost example and export checklist for a small team.",
    "img": "/images/journal/crm-software-small-business-20261112.webp",
    "alt": "CRM Software for Small Business: Compare Fit, Cost and Exit — conceptual planning scene",
    "tag": "Planning Guides",
    "date": "Nov 12, 2026"
  },
  {
    "url": "/journal/finance-automation-guide/",
    "title": "Finance Automation Guide: Match, Approve and Reconcile",
    "excerpt": "Design a finance automation pilot with invoice matching, duplicate controls, human approval and a worked effort example before enabling external actions.",
    "img": "/images/journal/finance-automation-guide-20261112.webp",
    "alt": "Finance Automation Guide: Match, Approve and Reconcile — conceptual planning scene",
    "tag": "Planning Guides",
    "date": "Nov 12, 2026"
  },
  {
    "url": "/journal/small-business-bookkeeping-workflow/",
    "title": "Small-Business Bookkeeping Workflow: Capture, Reconcile and Close",
    "excerpt": "Organize supporting records, review transaction classifications and reconcile bank activity with an original cash-versus-profit example for a small business.",
    "img": "/images/journal/small-business-bookkeeping-workflow-20261112.webp",
    "alt": "Small-Business Bookkeeping Workflow: Capture, Reconcile and Close — conceptual planning scene",
    "tag": "Planning Guides",
    "date": "Updated Nov 18, 2026"
  },
  {
    "url": "/journal/business-process-automation/",
    "title": "Business Process Automation: Ownership, Cost and Controls",
    "excerpt": "Map an end-to-end process, assign approval and exception owners, and evaluate a purchase-request automation with original cost and sensitivity examples.",
    "img": "/images/journal/business-process-automation-20261111.webp",
    "alt": "Business Process Automation: Ownership, Cost and Controls — conceptual planning scene",
    "tag": "Planning Guides",
    "date": "Updated Dec 11, 2026"
  },
  {
    "url": "/journal/crm-automation-guide/",
    "title": "CRM Automation Guide: Clean Records, Rules and Exceptions",
    "excerpt": "Assign field authority, reconcile contact imports and test safe record transitions before using CRM automation across sales and service.",
    "img": "/images/journal/crm-automation-guide-20261111.webp",
    "alt": "CRM Automation Guide: Clean Records, Rules and Exceptions — conceptual planning scene",
    "tag": "Planning Guides",
    "date": "Nov 11, 2026"
  },
  {
    "url": "/journal/customer-service-automation/",
    "title": "Customer-Service Automation: Escalation and Real Resolution",
    "excerpt": "Design support routing and human handoff, measure reopened tickets with clear denominators, and calculate a bounded customer-service capacity example.",
    "img": "/images/journal/customer-service-automation-20261111.webp",
    "alt": "Customer-Service Automation: Escalation and Real Resolution — conceptual planning scene",
    "tag": "Planning Guides",
    "date": "Nov 11, 2026"
  },
  {
    "url": "/journal/email-marketing-automation/",
    "title": "Email Marketing Automation: Triggers, Stops and Metrics",
    "excerpt": "Design a controlled email sequence with send-time suppression, goal exits and unique-recipient reporting. Includes an original delivery reconciliation.",
    "img": "/images/journal/email-marketing-automation-20261111.webp",
    "alt": "Email Marketing Automation: Triggers, Stops and Metrics — conceptual planning scene",
    "tag": "Planning Guides",
    "date": "Nov 11, 2026"
  },
  {
    "url": "/journal/how-to-start-a-business/",
    "title": "How to Start a Business: Evidence Gates and a Launch Plan",
    "excerpt": "Build a US-focused launch plan around customer evidence, delivery capacity, cash timing and official requirements before increasing commitments.",
    "img": "/images/journal/how-to-start-a-business-20261111.webp",
    "alt": "How to Start a Business: Evidence Gates and a Launch Plan — conceptual planning scene",
    "tag": "Planning Guides",
    "date": "Nov 11, 2026"
  },
  {
    "url": "/journal/marketing-automation-small-business/",
    "title": "Marketing Automation for Small Business: A Measurable Pilot",
    "excerpt": "Plan one marketing journey with eligibility, suppression and sales handoff rules, then measure an original contribution-based pilot example.",
    "img": "/images/journal/marketing-automation-small-business-20261111.webp",
    "alt": "Marketing Automation for Small Business: A Measurable Pilot — conceptual planning scene",
    "tag": "Planning Guides",
    "date": "Nov 11, 2026"
  },
  {
    "url": "/journal/sales-automation-guide/",
    "title": "Sales Automation Guide: Handoffs, Capacity and Pipeline",
    "excerpt": "Design accepted lead handoffs, calculate whole-lead capacity and separate weighted pipeline from actual cash before automating sales tasks.",
    "img": "/images/journal/sales-automation-guide-20261111.webp",
    "alt": "Sales Automation Guide: Handoffs, Capacity and Pipeline — conceptual planning scene",
    "tag": "Planning Guides",
    "date": "Nov 11, 2026"
  },
  {
    "url": "/journal/workflow-automation-guide/",
    "title": "Workflow Automation Guide: Build and Test Your First Process",
    "excerpt": "Plan workflow automation step by step: choose the process, write the trigger and owner, test failures and automate a plan review process with a worked example.",
    "img": "/images/journal/workflow-automation-guide-20261111.webp",
    "alt": "Workflow Automation Guide: Build and Test Your First Process — conceptual planning scene",
    "tag": "Planning Guides",
    "date": "Updated Dec 10, 2026"
  },
  {
    "url": "/journal/bakery-business-plan/",
    "title": "Bakery Business Plan: Example, Costs & Break-Even",
    "excerpt": "Free bakery business plan outline with a filled example: startup costs, batch pricing, waste-adjusted break-even and weekly cash. Copy it into your plan.",
    "img": "/images/journal/bakery-business-plan-20261107.webp",
    "alt": "Bakery owner reviewing a paper batch sheet and calculator beside bread trays",
    "tag": "Planning Guides",
    "date": "Updated Dec 9, 2026"
  },
  {
    "url": "/journal/consulting-business-plan/",
    "title": "Consulting Business Plan: Scope, Delivery Hours & Cash",
    "excerpt": "Write a consulting business plan around a clear client problem, deliverables, project hours, retainer capacity and payment timing, with a worked model.",
    "img": "/images/journal/consulting-business-plan-20261107.webp",
    "alt": "Independent consultant reviewing client work folders and a paper capacity calendar",
    "tag": "Planning Guides",
    "date": "Updated Nov 10, 2026"
  },
  {
    "url": "/journal/hotel-business-plan/",
    "title": "Hotel Business Plan: Room Nights, Occupancy & Operating Cash",
    "excerpt": "Build a small hotel business plan with occupancy, ADR, RevPAR, operating costs and payment timing, using clear room-night math and a downside model.",
    "img": "/images/journal/hotel-business-plan-20261107.webp",
    "alt": "Boutique hotel manager reviewing a paper room grid beside brass room-key hooks",
    "tag": "Planning Guides",
    "date": "Updated Nov 10, 2026"
  },
  {
    "url": "/journal/insurance-agency-business-plan/",
    "title": "Insurance Agency Business Plan: Policies, Renewals & Cash",
    "excerpt": "Write an insurance agency business plan with quote-to-bind assumptions, renewal cohorts, operating capacity and cash scenarios.",
    "img": "/images/journal/insurance-agency-business-plan-20261107.webp",
    "alt": "Insurance agency owner reviewing anonymous policy folders and a calculator",
    "tag": "Planning Guides",
    "date": "Updated Dec 6, 2026"
  },
  {
    "url": "/journal/record-label-business-plan/",
    "title": "How to Start a Record Label: Business Plan, Costs and Rights",
    "excerpt": "How to start a record label step by step: LLC and EIN, rights, distribution, royalties and first-release costs, plus a business plan with a release budget.",
    "img": "/images/journal/record-label-business-plan-20261107.webp",
    "alt": "Independent label producer reviewing release folders and headphones at a studio desk",
    "tag": "Planning Guides",
    "date": "Updated Dec 11, 2026"
  },
  {
    "url": "/journal/spa-business-plan/",
    "title": "Spa Business Plan: Appointments, Room Capacity & Cash",
    "excerpt": "Write a day spa business plan using appointment lengths, staff and room capacity, no-shows, product costs and payment timing, with a downside case.",
    "img": "/images/journal/spa-business-plan-20261107.webp",
    "alt": "Day-spa owner reviewing appointment cards at a reception desk with folded linen",
    "tag": "Planning Guides",
    "date": "Updated Nov 10, 2026"
  },
  {
    "url": "/journal/travel-agency-business-plan/",
    "title": "Travel Agency Business Plan: Booking Value, Fees & Cash",
    "excerpt": "Build a travel agency business plan that separates booking value, client and supplier funds, agency fees, service hours and refund risk, with an example.",
    "img": "/images/journal/travel-agency-business-plan-20261107.webp",
    "alt": "Travel advisor reviewing anonymous booking folders beside a globe and route cards",
    "tag": "Planning Guides",
    "date": "Updated Nov 14, 2026"
  },
  {
    "url": "/journal/bar-brewery-business-plan/",
    "title": "Bar and Brewery Business Plan: Seats, Batches & Cash",
    "excerpt": "Compare a bar and a brewery business plan using seat capacity, saleable batch volume, stock, costs and cash timing, with two worked operating models.",
    "img": "/images/journal/bar-brewery-business-plan-20261106.webp",
    "alt": "Taproom manager reviewing stock cards beside glassware and stainless brewing tanks",
    "tag": "Planning Guides",
    "date": "Nov 6, 2026"
  },
  {
    "url": "/journal/business-plan-for-a-loan/",
    "title": "Business Plan for a Loan: Funding Uses, Cash & Repayment",
    "excerpt": "Prepare a lender-facing business plan with a traceable funding request, a cash schedule and a late-collection scenario that tests repayment capacity.",
    "img": "/images/journal/business-plan-for-a-loan-20261106.webp",
    "alt": "Workshop owner comparing a supplier quote, cash forecast papers and a calculator",
    "tag": "Planning Guides",
    "date": "Updated Dec 4, 2026"
  },
  {
    "url": "/journal/business-plan-guide/",
    "title": "Business Plan Guide: From Evidence to a Working Cash and Capacity Plan",
    "excerpt": "Write a business plan that links customer evidence, delivery capacity, cash forecasts and funding needs. Includes a worked plan and an appendix checklist.",
    "img": "/images/journal/business-plan-guide-20261106.webp",
    "alt": "Overhead planning notebook, calculator and objects representing several small business models",
    "tag": "Planning Guides",
    "date": "Updated Dec 4, 2026"
  },
  {
    "url": "/journal/farm-business-plan/",
    "title": "Farm Business Plan: Yield, Seasonal Costs & Cash Timing",
    "excerpt": "Create a farm business plan linking usable yield, sales channels, labor, seasonal costs and cash receipts. Work through a small crop example and downside.",
    "img": "/images/journal/farm-business-plan-20261106.webp",
    "alt": "Grower checking a clipboard beside seedling trays and harvested produce",
    "tag": "Planning Guides",
    "date": "Nov 6, 2026"
  },
  {
    "url": "/journal/nonprofit-business-plan/",
    "title": "Nonprofit Business Plan: Mission, Funding & Delivery Capacity",
    "excerpt": "Build a nonprofit business plan with a program budget, funding assumptions, delivery milestones and a worked funding example.",
    "img": "/images/journal/nonprofit-business-plan-20261106.webp",
    "alt": "Community coordinator reviewing budget papers in a neighborhood food packing workspace",
    "tag": "Planning Guides",
    "date": "Updated Dec 6, 2026"
  },
  {
    "url": "/journal/real-estate-business-plan/",
    "title": "Real Estate Business Plan: Pipeline, Capacity & Cash Example",
    "excerpt": "Build a real estate business plan around your service, a reconciled sales pipeline, delivery hours, fee assumptions and closing cash, with an example.",
    "img": "/images/journal/real-estate-business-plan-20261106.webp",
    "alt": "Real estate professional reviewing property folders, a house model and a calendar",
    "tag": "Planning Guides",
    "date": "Nov 6, 2026"
  },
  {
    "url": "/journal/security-business-plan/",
    "title": "Security Company Business Plan: Staffing, Coverage & Cash",
    "excerpt": "Build a security company business plan around service scope, billable coverage, paid hours, relief staffing and payroll cash, with a contract example.",
    "img": "/images/journal/security-business-plan-20261106.webp",
    "alt": "Security operations coordinator reviewing shift cards at an unmarked dispatch desk",
    "tag": "Planning Guides",
    "date": "Nov 6, 2026"
  },
  {
    "url": "/journal/short-term-rental-business-plan/",
    "title": "Short-Term Rental Business Plan: Occupancy, Turnover & Cash",
    "excerpt": "Plan a short-term rental with occupancy, cleaning costs per stay, fees, cash timing and a lower-booking scenario, using a reconciled property example.",
    "img": "/images/journal/short-term-rental-business-plan-20261106.webp",
    "alt": "Property host reviewing a booking calendar beside linens and keys in a guest apartment",
    "tag": "Planning Guides",
    "date": "Nov 6, 2026"
  },
  {
    "url": "/journal/accounting-firm-business-plan/",
    "title": "Accounting Firm Business Plan: Client Capacity, Fees & Cash",
    "excerpt": "Build an accounting practice business plan around service scope, client hours, review capacity, fees and collections, with a filled monthly example.",
    "img": "/images/journal/accounting-firm-business-plan-20261105.webp?v=00e8d1397423",
    "alt": "Silver-haired accounting practice owner planning client work beside anonymous folders",
    "tag": "Planning Guides",
    "date": "Nov 5, 2026"
  },
  {
    "url": "/journal/business-plan-examples/",
    "title": "Business Plan Examples: Choose a Model, Then Test Its Numbers",
    "excerpt": "Find worked business plan examples by business type and decision, with links to funding, sales and cash projection templates.",
    "img": "/images/journal/business-plan-examples-20261105.webp?v=2cf59a912774",
    "alt": "Planning binder with separate retail, service and equipment-rental planning objects",
    "tag": "Planning Guides",
    "date": "Updated Dec 4, 2026"
  },
  {
    "url": "/journal/crm-for-solopreneurs/",
    "title": "CRM for Solopreneurs: A Simple Pipeline & Follow-Up Workflow",
    "excerpt": "Set up a solopreneur CRM with clear stages, unique contacts, dated next actions and separate bookings, invoices and receipts, with a worked pipeline.",
    "img": "/images/journal/crm-for-solopreneurs-20261105.webp?v=4a24e0427e88",
    "alt": "Solo creative professional organizing prospect cards and a follow-up calendar",
    "tag": "Planning Guides",
    "date": "Nov 5, 2026"
  },
  {
    "url": "/journal/entrepreneurial-skills-practice-plan/",
    "title": "Entrepreneurial Skills: A 14-Day Practice Plan With Evidence",
    "excerpt": "Practice entrepreneurial skills with customer interviews, pricing, cash, delivery estimates and small experiments in a 14-day plan with weekly review.",
    "img": "/images/journal/entrepreneurial-skills-practice-plan-20261105.webp?v=96daca81eea3",
    "alt": "Entrepreneur practicing a customer interview beside a handmade product prototype",
    "tag": "Planning Guides",
    "date": "Nov 5, 2026"
  },
  {
    "url": "/journal/farmers-market-business-plan/",
    "title": "Farmers Market Business Plan: Stall Costs, Waste & Cash",
    "excerpt": "Plan a farmers market stall with sell-through, samples, spoilage, market-day costs and owner time. Follow a filled example and a rainy-day cash test.",
    "img": "/images/journal/farmers-market-business-plan-20261105.webp?v=bc74bb7a376e",
    "alt": "Produce vendor arranging vegetable crates at a morning farmers market",
    "tag": "Planning Guides",
    "date": "Updated Dec 9, 2026"
  },
  {
    "url": "/journal/landscape-business-plan/",
    "title": "Landscape Business Plan: Crew Hours, Route Costs & Cash",
    "excerpt": "Write a landscape maintenance business plan with crew-hours, travel, weekly visit capacity, costs and collection timing. Includes a weather-delay scenario.",
    "img": "/images/journal/landscape-business-plan-20261105.webp?v=f5837c46b8ae",
    "alt": "Landscape crew lead reviewing a clipboard beside a maintenance truck and gardening tools",
    "tag": "Planning Guides",
    "date": "Nov 5, 2026"
  },
  {
    "url": "/journal/operations-dashboard-example/",
    "title": "Operations Dashboard Example: Backlog, Quality & Capacity",
    "excerpt": "Create an operations dashboard that reconciles demand, completions, cancellations, rework and next-week capacity. Includes a small-workshop example.",
    "img": "/images/journal/operations-dashboard-example-20261105.webp?v=0a29cb5f87f0",
    "alt": "Workshop dispatch station with separate job-card trays, quality tools and packaged products",
    "tag": "Planning Guides",
    "date": "Updated Nov 10, 2026"
  },
  {
    "url": "/journal/client-dashboard-example/",
    "title": "Client Dashboard Example: Outcomes, Progress & Decisions",
    "excerpt": "Build a client dashboard that separates accepted work, deduplicated results, spend and decisions. Includes a fictional agency report and privacy checklist.",
    "img": "/images/journal/client-dashboard-example-20261104.webp?v=72f560034579",
    "alt": "Agency lead discussing a conceptual report with a client at a desk",
    "tag": "Planning Guides",
    "date": "Nov 4, 2026"
  },
  {
    "url": "/journal/ecommerce-business-plan/",
    "title": "Ecommerce Business Plan: Free Template, Sample and Worked Example",
    "excerpt": "Free ecommerce business plan template (Word and PDF) with a section-by-section sample, startup costs, unit economics per order and a worked returns and cash example.",
    "img": "/images/journal/ecommerce-business-plan-20261104.webp?v=ba274c6d4283",
    "alt": "Ecommerce owner inspecting a returned garment beside separate stock and shipping containers",
    "tag": "Planning Guides",
    "date": "Updated Dec 6, 2026"
  },
  {
    "url": "/journal/fashion-line-business-plan/",
    "title": "Fashion Line Business Plan: Collection Costs, Sizes & Launch Cash",
    "excerpt": "Write a fashion line business plan with a small collection, size-level stock, returns, launch costs and cash. Includes a filled financial example.",
    "img": "/images/journal/fashion-line-business-plan-20261104.webp?v=98b4da7be4b7",
    "alt": "Fashion designer comparing fabric swatches beside garment sketches and a teal jacket",
    "tag": "Planning Guides",
    "date": "Nov 4, 2026"
  },
  {
    "url": "/journal/financial-dashboard-example/",
    "title": "Financial Dashboard Example: Profit, Cash & Working Capital",
    "excerpt": "Use a financial dashboard example to reconcile operating results, cash, receivables, payables and stock. Includes a transparent profit-to-cash bridge.",
    "img": "/images/journal/financial-dashboard-example-20261104.webp?v=ee77423175f7",
    "alt": "Calculator and financial planning papers beside a tablet with conceptual charts",
    "tag": "Planning Guides",
    "date": "Updated Nov 18, 2026"
  },
  {
    "url": "/journal/project-management-dashboard/",
    "title": "Project Management Dashboard: Budget, Capacity & Delivery",
    "excerpt": "Build a project management dashboard with current delivery status, milestone dates, blockers, owners and decisions you can trace.",
    "img": "/images/journal/project-management-dashboard-20261104.webp?v=5225b98cfc4d",
    "alt": "Project coordinator reviewing a physical task board with color-coded cards",
    "tag": "Planning Guides",
    "date": "Updated Dec 6, 2026"
  },
  {
    "url": "/journal/recruitment-company-business-plan/",
    "title": "Recruitment Company Business Plan: Fees, Capacity & Cash",
    "excerpt": "Recruitment agency business plan template (Word + PDF) with a filled example: niche, search capacity, placement fees, cash model, refund stress test and outline.",
    "img": "/images/journal/recruitment-company-business-plan-20261104.webp?v=2280215630a8",
    "alt": "Recruiter preparing anonymous candidate folders beside an interview desk",
    "tag": "Planning Guides",
    "date": "Updated Dec 19, 2026"
  },
  {
    "url": "/journal/store-performance-dashboard/",
    "title": "Store Performance Dashboard: Sales, Margin & Stock Example",
    "excerpt": "Build a store performance dashboard that reconciles orders, refunds, gross margin and available stock. Use a worked example and a weekly review template.",
    "img": "/images/journal/store-performance-dashboard-20261104.webp?v=25838e1ae502",
    "alt": "Shop owner reviewing stock and sales records in a clothing boutique",
    "tag": "Planning Guides",
    "date": "Updated Nov 10, 2026"
  },
  {
    "url": "/journal/planner-sizes-chart-printable-inserts/",
    "title": "Planner Sizes Chart: A5, Half Letter, A4 & Inserts",
    "excerpt": "Compare printable planner sizes and choose practical margins for punched or bound inserts. Test a single page before printing the full planner.",
    "img": "/images/journal/planner-sizes-chart-printable-inserts-cover-20261227.webp",
    "alt": "US Letter, 7 by 9, A5 and A6 planner pages drawn to scale inside each other",
    "tag": "Planning Guides",
    "date": "Updated Dec 27, 2026"
  },
  {
    "url": "/journal/small-business-balance-sheet-template/",
    "title": "Small Business Balance Sheet Template With a Filled Example",
    "excerpt": "Free small business balance sheet template in Excel with a filled example. Check that assets equal liabilities plus equity and see a credit sale flow through.",
    "img": "/images/journal/small-business-balance-sheet-cover-20261023.webp?v=20261023",
    "alt": "Small-business financial records, laptop and calculator on a workshop office desk",
    "tag": "Planning Guides",
    "date": "Updated Dec 16, 2026"
  },
  {
    "url": "/journal/inventory-count-sheet/",
    "title": "Inventory Count Sheet: Free Template and Filled Example",
    "excerpt": "Free inventory count sheet template in Excel and printable PDF. Record first counts and recounts, see the difference on every row and follow a filled example.",
    "img": "/images/journal/inventory-count-sheet-20261020.webp",
    "alt": "Hands counting textile stock beside a clipboard and labeled storage bins in a small stockroom.",
    "tag": "Planning Guides",
    "date": "Updated Dec 18, 2026"
  },
  {
    "url": "/journal/production-schedule-template/",
    "title": "Production Schedule Template for a Small Workshop",
    "excerpt": "Free production schedule template in Excel with a filled sample: three jobs on one workstation, daily capacity and a rush-order check for a small workshop.",
    "img": "/images/journal/production-schedule-template-20261020.webp",
    "alt": "Canvas pouch materials, sewing equipment and a weekly planning sheet arranged on a workshop bench.",
    "tag": "Planning Guides",
    "date": "Updated Dec 18, 2026"
  },
  {
    "tag": "Attendance Tracker",
    "title": "Free Homeschool Attendance Tracker and Printable Sheet",
    "date": "Updated Dec 10, 2026 · 5 min",
    "url": "/journal/homeschool-attendance-tracker/",
    "img": "/images/journal/homeschool-attendance-tracker-cover-20261015.webp",
    "alt": "Homeschool attendance tracker cover with a calendar, learning books and an attendance notebook",
    "excerpt": "Free homeschool attendance tracker with a printable sheet and Excel log. Record each child by date, count days toward your target and keep tidy records."
  },
  {
    "tag": "Student Planner",
    "title": "College Assignment Tracker: Free Excel and Google Sheets Template",
    "date": "Updated Dec 10, 2026 · 5 min",
    "url": "/journal/college-assignment-tracker/",
    "img": "/images/journal/college-assignment-tracker-cover-20261015.webp",
    "alt": "College assignment tracker cover showing a study desk, assignment list and deadline calendar",
    "excerpt": "Free college assignment tracker for Excel or Google Sheets, plus how to create your own in 5 steps and turn upcoming assignments into a weekly timeline."
  },
  {
    "tag": "Order Tracking",
    "title": "Small Business Order Tracking: Free Template and Worked Examples",
    "date": "Updated Dec 26, 2026 · 5 min",
    "url": "/journal/track-small-business-orders/",
    "img": "/images/journal/track-small-business-orders-cover-20261015.webp",
    "alt": "Small business order tracker cover showing parcels, an order checklist and a packing workspace",
    "excerpt": "How to track customer orders for a small business: a free Excel order tracker, the columns to use, order statuses and how to handle partial shipments."
  },
  {
    "url": "/journal/business-plan-financial-projections-service-example/",
    "title": "Business Plan Financial Projections: Service Business Example",
    "excerpt": "Separate billed revenue, operating result and cash in a service-business projection. Use a worked two-month worksheet with explicit assumptions.",
    "img": "/assets/img/workflows/business-plan-financial-projections-service-example-cover-v3.webp",
    "alt": "Business Plan Financial Projections: Service Business Example editorial planning illustration",
    "tag": "Planning Guides",
    "date": "Updated Nov 19, 2026"
  },
  {
    "url": "/journal/cash-flow-report-template-variance/",
    "title": "Cash Flow Report Template: Forecast vs Actual Variance",
    "excerpt": "Cash flow variance analysis explained: formula, favourable vs unfavourable, a worked $400 example and a free Excel forecast vs actual variance report template.",
    "img": "/assets/img/workflows/cash-flow-report-template-variance-cover-v3.webp",
    "alt": "Cash Flow Report Template: Forecast vs Actual Variance editorial planning illustration",
    "tag": "Planning Guides",
    "date": "Updated Dec 19, 2026"
  },
  {
    "url": "/journal/coffee-shop-business-plan-daily-capacity/",
    "title": "Coffee Shop Business Plan: Daily Capacity and Cost Example",
    "excerpt": "Build a coffee shop business plan with a daily cost example, a 77-order operating threshold, peak-hour capacity checks and a practical evidence checklist.",
    "img": "/assets/img/workflows/coffee-shop-business-plan-daily-capacity-cover-v3.webp",
    "alt": "Coffee Shop Business Plan: Daily Capacity and Cost Example editorial planning illustration",
    "tag": "Planning Guides",
    "date": "Updated Nov 10, 2026"
  },
  {
    "url": "/journal/construction-company-business-plan-milestone-cash/",
    "title": "Construction Company Business Plan: Milestone Cash Example",
    "excerpt": "Plan construction deposits, materials, labor and milestone collections with a dated cash schedule. Compare base cash with confirmed receipts only.",
    "img": "/assets/img/workflows/construction-company-business-plan-milestone-cash-cover-v3.webp",
    "alt": "Construction Company Business Plan: Milestone Cash Example editorial planning illustration",
    "tag": "Planning Guides",
    "date": "Updated Nov 10, 2026"
  },
  {
    "url": "/journal/content-marketing-plan-template-capacity/",
    "title": "Content Marketing Plan Template With a Capacity Check",
    "excerpt": "Use a content marketing plan template with a reusable brief, dated production blocks, review handoffs and a tested workload example that fits available hours.",
    "img": "/assets/img/workflows/content-marketing-plan-template-capacity-cover-v3.webp",
    "alt": "Content Marketing Plan Template With a Capacity Check editorial planning illustration",
    "tag": "Planning Guides",
    "date": "Updated Oct 29, 2026"
  },
  {
    "url": "/journal/create-your-own-printable-planner/",
    "title": "Create Your Own Printable Planner: Letter, A4 or A5",
    "excerpt": "Create your own printable planner in US Letter, A4 or A5. Follow tested daily, weekly and overnight presets, then troubleshoot PDF printing and keep a backup.",
    "img": "/assets/img/workflows/create-your-own-printable-planner-cover-v3.webp",
    "alt": "Create Your Own Printable Planner: Letter, A4 or A5 editorial planning illustration",
    "tag": "Planning Guides",
    "date": "Updated Oct 29, 2026"
  },
  {
    "url": "/journal/interior-design-business-plan-project-capacity/",
    "title": "Interior Design Business Plan: Scope, Deposits and Capacity",
    "excerpt": "Build an interior design business plan around project scope, revision hours, supplier deposits and delivery capacity using a worked studio example.",
    "img": "/assets/img/workflows/interior-design-business-plan-project-capacity-cover-v3.webp",
    "alt": "Interior Design Business Plan: Scope, Deposits and Capacity editorial planning illustration",
    "tag": "Planning Guides",
    "date": "Updated Oct 29, 2026"
  },
  {
    "url": "/journal/it-consulting-business-plan-retainer-capacity/",
    "title": "IT Consulting Business Plan: Retainer Hours and Capacity",
    "excerpt": "Plan an IT consulting business with retainer capacity, escalation buffers and a worked delivery-hours scenario.",
    "img": "/assets/img/workflows/it-consulting-business-plan-retainer-capacity-cover-v3.webp",
    "alt": "IT Consulting Business Plan: Retainer Hours and Capacity editorial planning illustration",
    "tag": "Planning Guides",
    "date": "Updated Dec 6, 2026"
  },
  {
    "url": "/journal/monthly-teacher-planner-lesson-preparation/",
    "title": "Monthly Teacher Planner: Lessons and Preparation Dates",
    "excerpt": "Plan monthly lessons with separate preparation deadlines, owners and materials. Includes a cross-month example and checks for due, overdue and ready work.",
    "img": "/assets/img/workflows/monthly-teacher-planner-lesson-preparation-cover-v3.webp",
    "alt": "Monthly Teacher Planner: Lessons and Preparation Dates editorial planning illustration",
    "tag": "Planning Guides",
    "date": "Updated Dec 12, 2026"
  },
  {
    "url": "/journal/one-page-business-plan-template-assumptions/",
    "title": "One-Page Business Plan Template With an Assumptions Log",
    "excerpt": "Create a one-page business plan with an assumptions log. Use a paid-pilot example to connect customer evidence, delivery hours and the next decision.",
    "img": "/assets/img/workflows/one-page-business-plan-template-assumptions-cover-v3.webp",
    "alt": "One-Page Business Plan Template With an Assumptions Log editorial planning illustration",
    "tag": "Planning Guides",
    "date": "Updated Nov 12, 2026"
  },
  {
    "url": "/journal/small-business-budget-template-monthly-variance/",
    "title": "Small Business Budget Template: Monthly Variance Review",
    "excerpt": "Compare monthly budget and actual results with signed variances, a volume-versus-cost example, incomplete-actual checks and clear zero-budget limits.",
    "img": "/assets/img/workflows/small-business-budget-template-monthly-variance-cover-v3.webp",
    "alt": "Small Business Budget Template: Monthly Variance Review editorial planning illustration",
    "tag": "Planning Guides",
    "date": "Updated Nov 27, 2026"
  },
  {
    "url": "/journal/trucking-company-business-plan-trip-cost/",
    "title": "Trucking Company Business Plan: Total-Mile Cost Example",
    "excerpt": "Build a trucking company business plan with loaded and empty miles, a worked fuel calculation and trip cash timing.",
    "img": "/assets/img/workflows/trucking-company-business-plan-trip-cost-cover-v3.webp",
    "alt": "Trucking Company Business Plan: Total-Mile Cost Example editorial planning illustration",
    "tag": "Planning Guides",
    "date": "Updated Dec 6, 2026"
  },
  {
    "url": "/journal/track-partial-shipments-backorders/",
    "title": "How to Track Partial Shipments and Backorders",
    "excerpt": "Track partial shipments and backorders by order line. See what each backorder status means, worked parcel examples and a customer message for split orders.",
    "img": "/images/journal/track-partial-shipments-backorders-20261011.webp?release=4d0cb492",
    "alt": "Packing desk with blue mugs in an outgoing parcel and additional mugs on a shelf for a later shipment.",
    "tag": "Order Tracking",
    "date": "Updated Dec 10, 2026"
  },
  {
    "url": "/journal/release-reserved-stock-cancelled-orders/",
    "title": "How to Release Reserved Stock After an Order Cancellation",
    "excerpt": "When an order is cancelled, release only confirmed unshipped units back to stock. Step-by-step checks and worked full and partial cancellation examples.",
    "img": "/images/journal/release-reserved-stock-cancelled-orders-20261011.webp",
    "alt": "Stockroom with a usable blue mug returning to a shelf and a chipped mug kept separately for inspection.",
    "tag": "Order Tracking",
    "date": "Updated Dec 10, 2026"
  },
  {
    "url": "/journal/batch-lot-traceability-log/",
    "title": "Batch and Lot Traceability: A Practical Log for Small Makers",
    "excerpt": "Build a batch and lot traceability log with linked receipts, production and shipments. Worked examples cover returns, unique lot counts and mock-trace evidence.",
    "img": "/images/journal/batch-lot-traceability-log-20261003.webp",
    "alt": "Candle-making workbench with raw materials, batch-tagged jars, a production clipboard and shipping carton.",
    "tag": "Planning Guides",
    "date": "Updated Nov 10, 2026"
  },
  {
    "url": "/journal/equipment-calibration-log/",
    "title": "Equipment Calibration Log: Template, Due Dates and Review",
    "excerpt": "Free equipment calibration log template with a scale calibration log sheet, due-date rules, certificate checks and out-of-tolerance examples.",
    "img": "/images/journal/equipment-calibration-log-20261003.webp",
    "alt": "Metrology bench with a caliper, micrometer, gauge blocks and calibration record clipboard.",
    "tag": "Planning Guides",
    "date": "Updated Dec 10, 2026"
  },
  {
    "url": "/journal/rental-equipment-maintenance-log/",
    "title": "Rental Equipment Maintenance Log: Inspections, Repairs and Availability",
    "excerpt": "Keep a rental equipment maintenance log with asset history, release checks and booking holds. Count overlapping downtime without double-counting.",
    "img": "/images/journal/rental-equipment-maintenance-log-cover-20261015.webp",
    "alt": "Equipment maintenance log cover showing a work light and service record",
    "tag": "Planning Guides",
    "date": "Updated Nov 4, 2026"
  },
  {
    "url": "/journal/cash-runway-template/",
    "title": "Cash Runway Template: A Monthly Plan With Reserve and Hiring Scenarios",
    "excerpt": "Build a monthly cash runway plan with reserve, hiring and collection-delay examples. Check the first reserve breach and keep payment timing visible.",
    "img": "/images/journal/cash-runway-template-20261002.webp",
    "alt": "Small-business owner planning monthly bills and cash dates beside a calendar and bank-record folder.",
    "tag": "Planning Guides",
    "date": "Updated Nov 2, 2026"
  },
  {
    "url": "/journal/client-profitability-analysis/",
    "title": "Client Profitability Analysis: Find the Work Behind Each Fee",
    "excerpt": "Calculate client contribution from fees, hours and delivery costs. Compare three agency clients, reconcile overhead and review an approved scope change.",
    "img": "/images/journal/client-profitability-analysis-20261002.webp",
    "alt": "Agency manager comparing three client project folders and time logs at a desk.",
    "tag": "Planning Guides",
    "date": "Updated Nov 2, 2026"
  },
  {
    "url": "/journal/marketing-agency-profit-margins/",
    "title": "Marketing Agency Profit Margins: Calculate Them Before Changing Prices",
    "excerpt": "The average marketing agency net profit margin was 13% in 2025. See what counts as good and calculate delivery, operating and net margin with a worked example.",
    "img": "/images/journal/marketing-agency-profit-margins-20261002.webp",
    "alt": "Agency owner reviewing a monthly income statement and calculator while colleagues work in a studio.",
    "tag": "Planning Guides",
    "date": "Updated Dec 19, 2026"
  },
  {
    "url": "/journal/purchase-order-tracker/",
    "title": "Purchase Order Tracker Template: Partial Deliveries & Balances",
    "excerpt": "Download a free purchase order tracker Excel template. Record ordered, accepted and cancelled quantities to calculate open balances for partial deliveries.",
    "img": "/images/journal/purchase-order-tracker-20261001.webp",
    "alt": "Receiving clerk comparing a purchase order with a partial delivery of cartons.",
    "tag": "Planning Guides",
    "date": "Updated Nov 10, 2026"
  },
  {
    "url": "/journal/small-engine-repair-business-plan/",
    "title": "Small Engine Repair Business Plan: A One-Technician Worked Example",
    "excerpt": "Plan a small engine repair business around capacity, job margin and cash, with worked examples for parts delays, weekly queues and comeback work.",
    "img": "/images/journal/small-engine-repair-business-plan-20261001.webp",
    "alt": "Small-engine repair shop owner planning appointments and services at a workshop desk.",
    "tag": "Planning Guides",
    "date": "Updated Nov 4, 2026"
  },
  {
    "url": "/journal/supplier-scorecard-template/",
    "title": "Supplier Scorecard Template: A Small-Business Example",
    "excerpt": "Build a supplier scorecard with clear delivery and quality measures, a weighted example, sample-size checks and a practical follow-up plan.",
    "img": "/images/journal/supplier-scorecard-template-cover-20261015.webp",
    "alt": "Supplier scorecard template cover with purchasing records and material samples",
    "tag": "Planning Guides",
    "date": "Updated Nov 10, 2026"
  },
  {
    "url": "/journal/caregiver-daily-log-template/",
    "title": "A caregiver daily log you can copy and adapt",
    "excerpt": "Download a free editable caregiver daily log. Record completed tasks, factual observations and acknowledged handoffs using a fictional family example.",
    "img": "/images/journal/caregiver-daily-log-template-cover-20261015.webp",
    "alt": "Caregiver daily log and handoff cover showing family members passing daily notes",
    "tag": "Planning Guides",
    "date": "Updated Oct 15, 2026"
  },
  {
    "url": "/journal/contract-renewal-workflow/",
    "title": "A contract renewal workflow that gives you time to decide",
    "excerpt": "Track contract sources, notice deadlines, approvals and delivery evidence. Use a fictional renewal register without confusing a reminder with a sent notice.",
    "img": "/images/journal/contract-renewal-workflow-20260930.webp",
    "alt": "Business owner checking a contract, calendar and renewal decision checklist",
    "tag": "Planning Guides",
    "date": "Updated Nov 2, 2026"
  },
  {
    "url": "/journal/repair-shop-parts-inventory/",
    "title": "How to track repair-shop parts from shelf to work order",
    "excerpt": "Track repair shop parts by SKU, work order and movement. Worked examples cover reservations, approved substitutions, delayed parts and stock checks.",
    "img": "/images/journal/repair-shop-parts-inventory-20260930.webp",
    "alt": "Repair technician comparing a filter and parts bins with a work order",
    "tag": "Planning Guides",
    "date": "Updated Nov 4, 2026"
  },
  {
    "url": "/journal/agency-capacity-planning-example/",
    "title": "Agency capacity planning with a three-person example",
    "excerpt": "Calculate agency capacity by role and week. Worked examples cover contractor review time, estimate changes and remaining work versus remaining capacity.",
    "img": "/images/journal/agency-capacity-planning-example-20260929.webp",
    "alt": "Agency team planning retainer and project hours against monthly capacity",
    "tag": "Planning Guides",
    "date": "Updated Nov 10, 2026"
  },
  {
    "url": "/journal/how-much-inventory-start-boutique/",
    "title": "How much inventory do you need to start a boutique?",
    "excerpt": "Calculate an opening boutique inventory budget, then check styles, sizes, landed costs and supplier pack minimums with a worked 120-to-192-unit comparison.",
    "img": "/images/journal/how-much-inventory-start-boutique-20260929.webp",
    "alt": "Boutique owner planning an opening clothing assortment by size and purchase budget",
    "tag": "Planning Guides",
    "date": "Updated Dec 9, 2026"
  },
  {
    "url": "/journal/how-to-track-consignment-inventory/",
    "title": "How to track consignment inventory from intake to payout",
    "excerpt": "Track consignment inventory from item intake to sale and payout. Preserve ownership, agreement versions, commission calculations, refunds and custody evidence.",
    "img": "/images/journal/how-to-track-consignment-inventory-20260929.webp",
    "alt": "Tagged consignment items and owner records prepared for a payout review",
    "tag": "Planning Guides",
    "date": "Updated Dec 9, 2026"
  },
  {
    "url": "/journal/cash-flow-forecast-template-example/",
    "title": "Cash Flow Forecast Template: Free 13-Week Excel Example",
    "excerpt": "Download a free 13-week cash-flow forecast for Excel or Google Sheets. Follow the worked example, delayed receipt scenario and reconciled weekly rollover.",
    "img": "/images/journal/cash-flow-forecast-template-example-v2.jpg",
    "alt": "Shop owner reviewing a 13-week cash flow chart and invoices under 13-Week Cash Flow",
    "tag": "Planning Guides",
    "date": "Updated Dec 4, 2026"
  },
  {
    "url": "/journal/equipment-rental-business-plan-example/",
    "title": "Equipment Rental Business Plan Example: Utilization and Cash",
    "excerpt": "Plan an equipment rental business with unit economics, cash and utilization examples. Check turnaround and maintenance before confirming availability.",
    "img": "/images/journal/equipment-rental-business-plan-example-v2.jpg",
    "alt": "Event lighting rental team inspecting equipment and a booking handoff under Equipment Rental Plan",
    "tag": "Planning Guides",
    "date": "Updated Nov 10, 2026"
  },
  {
    "url": "/journal/freelance-business-plan-example/",
    "title": "Freelance Business Plan: Capacity, Pricing and a 90-Day Example",
    "excerpt": "Build a freelance business plan with pricing and monthly capacity examples. Separate logged hours, remaining work, milestone approval and cash collection.",
    "img": "/images/journal/freelance-business-plan-example-v2.jpg",
    "alt": "Freelance designer reviewing client work and a calendar under Freelance Business Plan",
    "tag": "Planning Guides",
    "date": "Updated Nov 10, 2026"
  },
  {
    "url": "/journal/one-page-marketing-plan-example/",
    "title": "One-Page Marketing Plan Template With a Worked $600 Budget",
    "excerpt": "Use a one-page marketing plan example to define an offer, a test budget, an acquisition threshold and a dated review rule.",
    "img": "/images/journal/one-page-marketing-plan-example-v2.jpg",
    "alt": "Boutique marketing plan with audience, offer, channels, budget and calendar under One-Page Marketing Plan",
    "tag": "Planning Guides",
    "date": "Updated Dec 4, 2026"
  },
  {
    "url": "/journal/retail-store-business-plan-example/",
    "title": "Retail Store Business Plan Example: A Boutique’s First 90 Days",
    "excerpt": "Use a retail store business plan example with sales, gross profit, opening stock and inventory replenishment assumptions.",
    "img": "/images/journal/retail-store-business-plan-example-v2.jpg",
    "alt": "Boutique owner assembling clothing stock, size plan, shipping supplies and a sales forecast under Retail Business Plan",
    "tag": "Planning Guides",
    "date": "Updated Dec 6, 2026"
  },
  {
    "url": "/journal/saas-business-plan-template-example/",
    "title": "SaaS Business Plan Template: Runway and Subscription Math",
    "excerpt": "Free SaaS business plan template (Word + PDF) with a worked example: customer evidence, MRR bridge, churn, costs, cash runway and dated decision gates.",
    "img": "/images/journal/saas-business-plan-template-example-v2.jpg",
    "alt": "Founder reviewing subscriber growth and cash runway charts under SaaS Business Plan",
    "tag": "Planning Guides",
    "date": "Updated Dec 19, 2026"
  },
  {
    "url": "/journal/small-business-budget-example/",
    "title": "Small Business Budget Example: Plan Costs, Then Compare Actuals",
    "excerpt": "Business budget example for a small business: a worked $8,000 monthly budget, budget vs actual, cash check and reforecast, with a free budget template.",
    "img": "/images/journal/small-business-budget-example-v2.jpg",
    "alt": "Owner comparing planned and actual costs on two budget sheets under Small Business Budget",
    "tag": "Planning Guides",
    "date": "Updated Dec 26, 2026"
  },
  {
    "url": "/journal/weekly-digital-planner-small-business/",
    "title": "Weekly Digital Planner for Small Business: A Filled Plan",
    "excerpt": "Build a weekly business plan around delivery hours, customer promises and cash commitments. Includes a filled schedule, overload check and Friday handoff.",
    "img": "/images/journal/weekly-digital-planner-small-business-v2.jpg",
    "alt": "Tablet weekly calendar beside small-business parcels and task notes under Weekly Digital Plan",
    "tag": "Planning Guides",
    "date": "Updated Jan 1, 2027"
  },
  {
    "url": "/journal/academic-planner-school-year/",
    "title": "Academic Planner: What It Is and How to Plan a School Year",
    "excerpt": "Plan the 2026–27 or 2027–28 school year: college vs high school academic planners, homework tracking, credit-hour study time and a worked example.",
    "img": "/images/journal/academic-planner-school-year-text-20260926.jpg",
    "alt": "Academic Planner: Plan Your School Year headline beside monthly and weekly planner pages on a desk",
    "tag": "Planning Guides",
    "date": "Updated Dec 13, 2026"
  },
  {
    "url": "/journal/best-digital-planner-for-ipad/",
    "title": "Best Digital Planner and App for iPad: Formats Compared",
    "excerpt": "Compare iPad planner formats and apps for handwriting, reminders and projects. Includes a table for each job, a three-year cost example and a buying checklist.",
    "img": "/images/journal/best-digital-planner-for-ipad-20260919.jpg",
    "alt": "iPad beside an Apple Pencil showing a digital planner with monthly, weekly, and daily layouts",
    "tag": "Planning Guides",
    "date": "Updated Dec 27, 2026"
  },
  {
    "url": "/journal/digital-planner-app-how-it-works/",
    "title": "Digital Planner App: Compare PDF, Notion and Offline HTML",
    "excerpt": "Compare PDF, task apps, Notion and local HTML planners. Check saved records, offline access and recoverable backups before moving your planning system.",
    "img": "/images/journal/digital-planner-app-how-it-works-20260919.jpg",
    "alt": "iPad showing a weekly digital planner beside a laptop with a typed planning workspace",
    "tag": "Planning Guides",
    "date": "Updated Nov 10, 2026"
  },
  {
    "url": "/journal/digital-planner-for-ipad-setup/",
    "title": "Digital Planner for iPad: Setup Guide and Free Options",
    "excerpt": "Check planner formats on your iPad, test import and links, and troubleshoot missing edits or offline access. Keep working copies and backups distinct.",
    "img": "/images/journal/digital-planner-for-ipad-setup-20260919.jpg",
    "alt": "iPad showing a linked digital planner weekly layout beside an Apple Pencil and Files app",
    "tag": "Planning Guides",
    "date": "Updated Dec 27, 2026"
  },
  {
    "url": "/journal/free-digital-planner-for-ipad/",
    "title": "Free Digital Planner for iPad: Where to Actually Get One",
    "excerpt": "Find a free digital planner for iPad and choose between PDF, Goodnotes, Notion, and offline HTML with practical setup and backup tips.",
    "img": "/images/journal/free-digital-planner-for-ipad-20260919.jpg",
    "alt": "iPad showing a handwritten weekly digital planner beside an Apple Pencil",
    "tag": "Planning Guides",
    "date": "Updated Nov 10, 2026"
  },
  {
    "url": "/journal/daily-planner-2026-free-layouts/",
    "title": "Daily Planner 2026: Free Layouts and Practical Picks",
    "excerpt": "Compare practical daily planner 2026 layouts, formats, and setup steps with a realistic worked example for US readers.",
    "img": "/images/journal/daily-planner-2026-free-layouts-20260918.jpg",
    "alt": "Open 2026 daily planner showing priorities, time blocks, appointments, and notes beside a tablet",
    "tag": "Planning Guides",
    "date": "Updated Dec 12, 2026"
  },
  {
    "url": "/journal/monthly-planner-2026-best-layouts/",
    "title": "Monthly Planner 2026: 5 Layouts Compared, With an Example",
    "excerpt": "Compare the best monthly planner 2026 layouts, see a worked March example, and choose a calendar, dashboard, or two-page format.",
    "img": "/images/journal/monthly-planner-2026-best-layouts-20260918.jpg",
    "alt": "Open monthly planner 2026 showing a calendar grid, priorities, and notes for a realistic March planning example",
    "tag": "Planning Guides",
    "date": "Updated Dec 27, 2026"
  },
  {
    "url": "/journal/weekly-planner-2026-free-templates/",
    "title": "Free Weekly Planner Template: Undated Printable PDF",
    "excerpt": "Choose a weekly planner layout for fixed events, priorities and follow-up. Compare dated and undated layouts and plan a weekly review.",
    "img": "/images/journal/weekly-planner-2026-free-templates-20260918.jpg",
    "alt": "Open 2026 weekly planner showing priorities, appointments, daily tasks, and a short weekly review",
    "tag": "Planning Guides",
    "date": "Updated Dec 9, 2026"
  },
  {
    "url": "/journal/a5-planner-sizes-layouts-digital-options/",
    "title": "A5 Planner Inserts 2027: Sizes, Layouts and a Free Printable",
    "excerpt": "Free 2027 A5 planner inserts PDF (148 × 210 mm): monthly, weekly, goals and habit pages. Plus A5 vs Half Letter, ring fit and how to print A5 refills.",
    "img": "/assets/img/journal-responsive/a5-planner-sizes-layouts-digital-options-1280.webp",
    "alt": "Open A5 planner showing a weekly layout beside a tablet with a digital planner page",
    "tag": "Planning Guides",
    "date": "Updated Dec 12, 2026"
  },
  {
    "url": "/journal/daily-digital-planner/",
    "title": "Daily Digital Planner: How It Works and Setup Guide",
    "excerpt": "What a daily digital planner is, how PDF, offline and cloud planners compare, and a worked example day you can copy. Includes backup tips and a paper option.",
    "img": "/images/journal/daily-digital-planner-20260918.jpg",
    "alt": "Open daily digital planner showing priorities, time blocks, notes, and a completed day",
    "tag": "Planning Guides",
    "date": "Updated Dec 10, 2026"
  },
  {
    "url": "/journal/daily-planner-complete-guide/",
    "title": "Daily Planner Template: Free PDF and Practical Planning Guide",
    "excerpt": "Build a daily planner around fixed commitments, flexible work and transition time. Follow a worked example and choose a layout you can reuse.",
    "img": "/assets/img/journal-responsive/daily-planner-complete-guide-1280.webp",
    "alt": "Open daily planner with three priorities, fixed appointments, time blocks, and an end-of-day review",
    "tag": "Planning Guides",
    "date": "Updated Dec 7, 2026"
  },
  {
    "url": "/journal/day-planner-vs-daily-planner/",
    "title": "Day Planner vs Daily Planner: What Is the Difference?",
    "excerpt": "Day planner and daily planner usually mean the same thing. Compare layouts, test a realistic daily time budget and choose a simple calendar-to-task workflow.",
    "img": "/assets/img/journal-responsive/day-planner-vs-daily-planner-1280.webp",
    "alt": "Open day planner beside a calendar with hourly schedule blocks and a digital tablet planner",
    "tag": "Planning Guides",
    "date": "Updated Jan 1, 2027"
  },
  {
    "url": "/journal/hourly-planner-best-free-digital-layouts/",
    "title": "Hourly Planner: Daily Time Blocks and Weekly Layouts",
    "excerpt": "Choose an hourly planner layout and calculate how much usable time remains between appointments, buffers and focused work.",
    "img": "/assets/img/journal-responsive/hourly-planner-best-free-digital-layouts-1280.webp",
    "alt": "Open hourly planner showing time blocks, priorities, and buffer space on a desk",
    "tag": "Planning Guides",
    "date": "Updated Jan 1, 2027"
  },
  {
    "url": "/journal/monthly-planner-free-templates/",
    "title": "Monthly Planner Template: Free PDF and Setup Examples",
    "excerpt": "Choose a free monthly planner layout for reminders, deadlines and multiday events. Review grid size and print fit before setting up the month.",
    "img": "/assets/img/journal-responsive/monthly-planner-free-templates-1280.webp",
    "alt": "Open monthly planner with commitments, goals, project milestones, and review notes arranged across one calendar spread.",
    "tag": "Planning Guides",
    "date": "Updated Dec 7, 2026"
  },
  {
    "url": "/journal/minimalist-planner/",
    "title": "Minimalist Planner: Why Less Structure Works Better",
    "excerpt": "Create a minimalist planner with a short task list, time anchors and a single next action. See how to keep a daily page readable.",
    "img": "/images/journal/minimalist-planner-20260918.jpg",
    "alt": "Open minimalist planner with three priorities, a short schedule, and a notes area on a clean desk",
    "tag": "Planning Guides",
    "date": "Updated Dec 7, 2026"
  },
  {
    "url": "/journal/adhd-planner-for-adults/",
    "title": "ADHD Planner for Adults: Daily Planning and Reset Guide",
    "excerpt": "Choose an adult ADHD planner layout by task: daily priorities, smaller actions or a departure routine. Compare printable pages, free worksheets and an app.",
    "img": "/images/journal/adhd-planner-for-adults-20260915.jpg",
    "alt": "Adult using a short visual daily plan, capture inbox and focus timer under the heading ADHD Planner That Sticks",
    "tag": "Planning Guides",
    "date": "Updated Dec 9, 2026"
  },
  {
    "url": "/journal/business-planner-weekly-review/",
    "title": "Weekly Business Planner: Free Review Template and Example",
    "excerpt": "Run a 20-minute weekly business review with a reusable template, cash and order checks, action owners, carry-forward decisions and closure evidence.",
    "img": "/images/journal/business-planner-weekly-review-20260915.jpg",
    "alt": "Small-business owner reviewing goals, orders, weekly sales, cash and next actions under the heading Plan the Business Week",
    "tag": "Planning Guides",
    "date": "Updated Nov 17, 2026"
  },
  {
    "url": "/journal/student-planner-guide/",
    "title": "Student Planner Guide: Organize Classes, Assignments and Exams",
    "excerpt": "Set up a student planner for classes, homework and exams. What the best planner for college students needs, a credit-hour study plan and a weekly review.",
    "img": "/images/journal/student-planner-guide-20260915.jpg",
    "alt": "College student organizing classes, assignments, exams and focus sessions under the heading Build a Student Planner",
    "tag": "Planning Guides",
    "date": "Updated Dec 12, 2026"
  },
  {
    "url": "/journal/supplier-quote-comparison/",
    "title": "Supplier Quote Comparison Template: Compare Total Costs",
    "excerpt": "Compare supplier quotes on specification, delivered cost, usable quantity and timing, with examples for pack rounding, surplus units and deposits.",
    "img": "/images/journal/supplier-quote-comparison-20260915.jpg",
    "alt": "Three supplier quote folders beside a parcel and calculator, with the heading Compare Supplier Quotes",
    "tag": "Planning Guides",
    "date": "Updated Nov 4, 2026"
  },
  {
    "url": "/journal/reorder-point-small-business/",
    "title": "Reorder Point Calculation for Small Business: Worked Examples",
    "excerpt": "Calculate a small-business reorder point with demand, lead time and safety stock. Check inventory position, open orders and shortages before delayed receipts.",
    "img": "/images/journal/reorder-point-20260915.jpg",
    "alt": "Organized stockroom with parcels, a low-stock shelf marker and the heading When to Reorder",
    "tag": "Planning Guides",
    "date": "Updated Nov 4, 2026"
  },
  {
    "tag": "Small Business Software",
    "title": "The Best Offline Small Business Software in 2026 (No Subscription)",
    "date": "Updated Dec 14, 2026 · 7 min",
    "url": "/journal/best-offline-small-business-software/",
    "img": "/images/products/repairbench-os/repairbench-os-owner-dashboard.jpg",
    "alt": "offline small business software dashboard showing revenue, gross profit and a job pipeline",
    "excerpt": "Looking for small business software that works offline with no monthly fee? See how one-time-purchase offline apps work and what to check before you buy."
  },
  {
    "tag": "Digital Planners",
    "title": "Offline Digital Planners: How to Choose, Test and Back Up",
    "date": "Updated Dec 7, 2026 · 6 min",
    "url": "/journal/offline-digital-planners-guide/",
    "img": "/images/products/ai-student-planner/ai-student-planner-dashboard-analytics.jpg",
    "alt": "offline digital planner dashboard with study time, tasks, streaks and analytics",
    "excerpt": "Compare offline digital planners, browser tools and editable PDFs. Test offline access, local saving, exports and backup before relying on a planner."
  },
  {
    "tag": "No Subscription",
    "title": "Subscription Fatigue Is Real: Why One-Time-Purchase, Offline Apps Win",
    "date": "Updated Oct 24, 2026 · 6 min",
    "url": "/journal/why-one-time-purchase-offline-apps/",
    "img": "/images/products/digital-homeschool-planner/digital-homeschool-planner-parent-command-center.jpg",
    "alt": "Subscription Fatigue Is Real: Why One-Time-Purchase, Offline Apps Win",
    "excerpt": "Compare one-time and subscription apps using a worked cost example, local-storage limits and a practical migration and backup checklist."
  },
  {
    "tag": "Inventory",
    "title": "Boutique Inventory Spreadsheet: Track Sizes, Colors and Stock",
    "date": "Updated Oct 24, 2026 · 5 min",
    "url": "/journal/boutique-inventory-spreadsheet/",
    "img": "/images/journal/boutique-inventory-spreadsheet-cover-20261015.webp",
    "alt": "Boutique inventory spreadsheet cover showing size-labeled clothing stock and a laptop",
    "excerpt": "Build a boutique inventory spreadsheet with variant SKUs, stock formulas, reservations, returns and a worked clothing-store example."
  },
  {
    "tag": "Inventory Software",
    "title": "Inventory Software Without a Subscription: What to Check Before Buying",
    "date": "Updated Dec 12, 2026 · 5 min",
    "url": "/journal/inventory-software-without-subscription/",
    "img": "/images/journal/inventory-software-buying-checklist.png",
    "alt": "Inventory software buying checklist covering sale and return tests, backup recovery and license costs",
    "excerpt": "Compare free, one-time purchase and subscription inventory software over three years, then test sales, returns, backups and exports before you buy."
  },
  {
    "tag": "Sales Tracking",
    "title": "How to Connect Sales and Inventory Tracking for a Small Shop",
    "date": "Updated Nov 4, 2026 · 5 min",
    "url": "/journal/sales-inventory-tracking-small-business/",
    "img": "/images/products/sales-management-system/8-dashboard-closeup.webp",
    "alt": "How to Connect Sales and Inventory Tracking for a Small Shop",
    "excerpt": "Connect sales, inventory, shipments and payments for a small business. Worked examples cover partial fulfillment, returns, reservations and bundle components."
  },
  {
    "tag": "Content Calendar",
    "title": "A 30-Day Content Calendar for a Clothing Brand",
    "date": "Updated Oct 31, 2026 · 5 min",
    "url": "/journal/content-calendar-clothing-brand/",
    "img": "/images/products/content-marketing-planner/content-marketing-planner-visual-content-calendar.jpg",
    "alt": "A 30-Day Content Calendar for a Clothing Brand",
    "excerpt": "Plan a clothing brand content calendar around verified product details, production time and size-level stock. Includes a launch hold-and-replace example."
  },
  {
    "tag": "Social Content",
    "title": "30 Boutique Social Media Post Ideas With Clear Sales CTAs",
    "date": "Updated Oct 31, 2026 · 6 min",
    "url": "/journal/boutique-social-media-post-ideas/",
    "img": "/images/products/content-marketing-planner/content-marketing-planner-content-hub.jpg",
    "alt": "30 Boutique Social Media Post Ideas With Clear Sales CTAs",
    "excerpt": "Pick boutique social media post ideas by customer question, verified product details and one clear next step. Includes three copyable briefs and checks."
  },
  {
    "tag": "Marketing Plan",
    "title": "Black Friday Marketing Plan for a Small Clothing Business",
    "date": "Updated Oct 24, 2026 · 5 min",
    "url": "/journal/black-friday-marketing-plan-small-business/",
    "img": "/images/products/content-marketing-planner/content-marketing-planner-analytics-what-sells.jpg",
    "alt": "Black Friday Marketing Plan for a Small Clothing Business",
    "excerpt": "Build a 2026 Black Friday marketing plan for your small clothing business. Use a free workback checklist for content, stock, offer terms and checkout tests."
  },
  {
    "tag": "Homeschool Schedule",
    "title": "Homeschool Schedule for Multiple Ages: Three Flexible Examples",
    "date": "Updated Nov 7, 2026 · 5 min",
    "url": "/journal/homeschool-schedule-multiple-ages/",
    "img": "/images/products/digital-homeschool-planner/digital-homeschool-planner-lesson-planner-calendar.jpg",
    "alt": "Homeschool Schedule for Multiple Ages: Three Flexible Examples",
    "excerpt": "Build a homeschool schedule for multiple ages with three worked examples, shared lessons, individual support blocks and accurate child-specific records."
  },
  {
    "tag": "Homeschool Planner",
    "title": "Choosing a Homeschool Planner for Multiple Children",
    "date": "Updated Nov 14, 2026 · 5 min",
    "url": "/journal/homeschool-planner-multiple-children/",
    "img": "/images/journal/homeschool-planner-multiple-children-cover-20261015.webp",
    "alt": "Homeschool weekly planner cover with two learner planning sheets and subject materials",
    "excerpt": "Choose a homeschool planner for multiple children with a practical checklist. Compare shared schedules, separate records, rescheduling, exports and backups."
  },
  {
    "tag": "Study Schedule",
    "title": "Exam Study Schedule Template: Plan the Weeks Before Finals",
    "date": "Updated Dec 7, 2026 · 5 min",
    "url": "/journal/exam-study-schedule-template/",
    "img": "/images/journal/exam-prep-20260915.jpg",
    "alt": "Study desk with a planning notebook, textbooks and a clock under the heading Plan Your Exam Prep",
    "excerpt": "Use a worked exam study schedule to plan practice, retrieval and error review before the exam. Adjust the plan when a study block goes missing."
  },
  {
    "url": "/journal/how-to-run-a-one-person-business-with-ai/",
    "title": "How to run a one-person business with AI",
    "excerpt": "Run a small AI workflow trial for a one-person business. Use approved inputs, review every draft and measure preparation, corrections and actual time saved.",
    "img": "/images/journal/one-person-business-ai-concept.jpg",
    "alt": "A solo business owner at a laptop with conceptual AI panels for research, writing, support and business records",
    "tag": "Planning Guides",
    "date": "Updated Nov 5, 2026"
  },
  {
    "url": "/journal/consignment-software-small-shops/",
    "title": "Consignment Software for Small Shops: What to Compare in 2026",
    "excerpt": "Compare consignment software for small resale shops: spreadsheets, offline apps, cloud systems and POS add-ons, plus a 5-step test before you buy.",
    "img": "/images/journal/consignment-software-types-compared-20261210.jpg",
    "alt": "Comparison of the four types of consignment software for small shops: spreadsheet, offline app, cloud software and POS add-on, with cost model, best fit and watch-outs",
    "tag": "Planning Guides",
    "date": "Dec 9, 2026"
  }
];
var heartSvg = '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 21s-7-4.6-9.3-8.4C1 9.5 2.4 6 5.6 6c1.9 0 3.2 1.1 4.4 2.6C11.2 7.1 12.5 6 14.4 6c3.2 0 4.6 3.5 2.9 6.6C19 16.4 12 21 12 21z"/></svg>';
var sprigSvg = '<svg width="58" height="20" viewBox="0 0 58 20" fill="none" stroke="currentColor" stroke-width="1.2"><path d="M2 18C16 18 24 10 32 2M32 2c-5 0-8 2-10 5M32 2c0 4-2 7-5 9"/></svg>';

var cardImages = {
  "/images/journal/track-partial-shipments-backorders-20261011.webp": {"srcset": "/images/cards/track-partial-shipments-backorders-20261011-320.webp 320w, /images/cards/track-partial-shipments-backorders-20261011-640.webp 640w, /images/journal/track-partial-shipments-backorders-20261011.webp 1599w"},
  "/images/journal/release-reserved-stock-cancelled-orders-20261011.webp": {"srcset": "/images/cards/release-reserved-stock-cancelled-orders-20261011-320.webp 320w, /images/cards/release-reserved-stock-cancelled-orders-20261011-640.webp 640w, /images/journal/release-reserved-stock-cancelled-orders-20261011.webp 1599w"},
  "/images/products/thumbs/business-runway-burn-rate-os.webp": {
    "srcset": "/images/cards/business-runway-burn-rate-os-320.webp 320w, /images/products/thumbs/business-runway-burn-rate-os.webp?v=20260928e 540w"
  },
  "/images/products/thumbs/cashflow-13-os.webp": {
    "srcset": "/images/cards/cashflow-13-os-320.webp 320w, /images/products/thumbs/cashflow-13-os.webp?v=20260928e 540w"
  },
  "/images/products/thumbs/agency-client-profitability-capacity-os.webp": {
    "srcset": "/images/cards/agency-client-profitability-capacity-os-320.webp 320w, /images/products/thumbs/agency-client-profitability-capacity-os.webp?v=20260928e 540w"
  },
  "/images/products/thumbs/renewguard-os.jpg": {
    "srcset": "/images/cards/renewguard-os-320.webp 320w, /images/cards/renewguard-os-480-oct12.webp 480w, /images/cards/renewguard-os-640.webp 640w, /images/products/thumbs/renewguard-os.jpg?v=20260928g 1040w"
  },
  "/images/products/thumbs/consignclear-os-v3.webp": {
    "srcset": "/images/cards/consignclear-os-v3-320.webp 320w, /images/products/thumbs/consignclear-os-v3.webp?v=20260928g 720w"
  },
  "/images/products/thumbs/calibratrack-os-v3.webp": {
    "srcset": "/images/cards/calibratrack-os-v3-320.webp 320w, /images/products/thumbs/calibratrack-os-v3.webp?v=20260928g 720w"
  },
  "/images/products/thumbs/repairbench-os.webp": {
    "srcset": "/images/cards/repairbench-os-320.webp 320w, /images/products/thumbs/repairbench-os.webp?v=20260928d 540w"
  },
  "/images/products/thumbs/ai-student-planner.webp": {
    "srcset": "/images/cards/ai-student-planner-320.webp 320w, /images/products/thumbs/ai-student-planner.webp?v=20260928g 540w"
  },
  "/images/products/thumbs/digital-homeschool-planner.webp": {
    "srcset": "/images/cards/digital-homeschool-planner-320.webp 320w, /images/products/thumbs/digital-homeschool-planner.webp?v=20260928g 540w"
  },
  "/images/products/thumbs/adhd-digital-planner.webp": {
    "srcset": "/images/cards/adhd-digital-planner-320.webp 320w, /images/products/thumbs/adhd-digital-planner.webp?v=20260928b 540w"
  },
  "/images/products/thumbs/boutique-business-planner.webp": {
    "srcset": "/images/cards/boutique-business-planner-320.webp 320w, /images/products/thumbs/boutique-business-planner.webp?v=20260928c 540w"
  },
  "/images/products/thumbs/small-business-planner-2026-2028.webp": {
    "srcset": "/images/cards/small-business-planner-2026-2028-320.webp 320w, /images/products/thumbs/small-business-planner-2026-2028.webp?v=20260928b 540w"
  },
  "/images/products/thumbs/caregiver-planner-aging-parents.webp": {
    "srcset": "/images/cards/caregiver-planner-aging-parents-320.webp 320w, /images/products/thumbs/caregiver-planner-aging-parents.webp?v=20260928d 540w"
  },
  "/images/products/thumbs/inventory-procurement-planner.webp": {
    "srcset": "/images/cards/inventory-procurement-planner-320.webp 320w, /images/products/thumbs/inventory-procurement-planner.webp?v=20260928d 540w"
  },
  "/images/products/thumbs/owneros-core.webp": {
    "srcset": "/images/cards/owneros-core-320.webp 320w, /images/products/thumbs/owneros-core.webp?v=20260928c 540w"
  },
  "/images/products/thumbs/batchtrace-os.webp": {
    "srcset": "/images/cards/batchtrace-os-320.webp 320w, /images/products/thumbs/batchtrace-os.webp?v=20260928f 540w"
  },
  "/images/products/thumbs/content-marketing-planner.webp": {
    "srcset": "/images/cards/content-marketing-planner-320.webp 320w, /images/products/thumbs/content-marketing-planner.webp?v=20260928f 540w"
  },
  "/images/products/thumbs/vendorpulse-os.webp": {
    "srcset": "/images/cards/vendorpulse-os-320.webp 320w, /images/products/thumbs/vendorpulse-os.webp?v=20260928f 540w"
  },
  "/images/products/thumbs/sales-management-system.webp": {
    "srcset": "/images/cards/sales-management-system-320.webp 320w, /images/products/thumbs/sales-management-system.webp?v=20260928f 540w"
  },
  "/images/products/thumbs/rentflow-os.webp": {
    "srcset": "/images/cards/rentflow-os-320.webp 320w, /images/products/thumbs/rentflow-os.webp?v=20260928e 540w"
  },
  "/images/products/thumbs/offline-ai-business-copilot.webp": {
    "srcset": "/images/cards/offline-ai-business-copilot-320.webp 320w, /images/products/thumbs/offline-ai-business-copilot.webp?v=20260928e 540w"
  },
  "/images/journal/batch-lot-traceability-log-20261003.webp": {
    "srcset": "/images/cards/batch-lot-traceability-log-20261003-480.webp 480w, /images/cards/batch-lot-traceability-log-20261003-800.webp 800w, /images/journal/batch-lot-traceability-log-20261003.webp 1200w"
  },
  "/images/journal/equipment-calibration-log-20261003.webp": {
    "srcset": "/images/cards/equipment-calibration-log-20261003-480.webp 480w, /images/cards/equipment-calibration-log-20261003-800.webp 800w, /images/journal/equipment-calibration-log-20261003.webp 1200w"
  },
  "/images/journal/rental-equipment-maintenance-log-20261003.webp": {
    "srcset": "/images/cards/rental-equipment-maintenance-log-20261003-480.webp 480w, /images/cards/rental-equipment-maintenance-log-20261003-800.webp 800w, /images/journal/rental-equipment-maintenance-log-20261003.webp 1200w"
  }
};
function cardImageAttrs(source,responsive){
  var image=responsive===false?null:cardImages[source.split('?')[0]];
  return 'src="'+source+'"'+(image?' srcset="'+image.srcset+'" sizes="auto, (max-width: 520px) calc(100vw - 48px), (max-width: 780px) 44vw, (max-width: 1100px) 30vw, 270px"':'');
}

function coverHTML(p,priority){
  if(p.img){
    var cover=p.thumb||p.img;
    return '<img '+cardImageAttrs(cover,priority!==undefined)+' alt="'+p.title+'" width="400" height="500" loading="'+(priority?'eager':'lazy')+'"'+(priority?' fetchpriority="high"':'')+' decoding="async"'+(p.fit==='contain'?' style="object-fit:contain;object-position:center;background:#0f1726"':'')+'>';
  }
  return '<div class="cover-mock" style="background:linear-gradient(155deg,'+p.m1+','+p.m2+')"><div class="md"></div><span class="mc">'+p.cat+'</span><span class="msprig">'+sprigSvg+'</span><div class="mt">'+p.title+'</div></div>';
}
function cardHTML(p,i){
  var price=(p.was?'<s>$'+p.was+'</s>':'')+'$'+p.price;
  var inner='<div class="pcover"><span class="heart">'+heartSvg+'</span>'+coverHTML(p,i===0)+'</div><div class="pcard-body"><h3>'+p.title+'</h3><div class="pr">'+price+'</div></div>';
  if(p.url) return '<a class="pcard" href="'+p.url+'" aria-label="'+p.title+'">'+inner+'</a>';
  return '<article class="pcard" data-cat="'+p.cat+'" data-idx="'+i+'" role="button" tabindex="0" aria-label="'+p.title+'">'+inner+'</article>';
}
function postHTML(p,i){
  var media = p.img ? '<img '+cardImageAttrs(p.img)+' alt="'+(p.alt||p.title)+'" width="600" height="400" loading="'+(i===0?'eager':'lazy')+'"'+(i===0?' fetchpriority="high"':'')+' decoding="async">' : '<div class="pd"></div><span class="ptag">'+p.tag+'</span>';
  var href = p.url || '/journal/';
  return '<a class="pcard journal-card" href="'+href+'" aria-label="'+p.title+'"><div class="pcover">'+media+'</div><div class="pcard-body"><h3>'+p.title+'</h3><div class="pr" style="font-family:Inter,system-ui,sans-serif;font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--terra)">'+p.tag+'</div><p style="font-size:13px;color:var(--faint);line-height:1.55;margin:8px 0 0">'+(p.excerpt||'')+'</p><div style="font-size:12px;color:var(--faint);margin-top:9px">'+p.date+'</div></div></a>';
}
function fill(id,h){var e=$(id);if(e)e.innerHTML=h;}
fill('featTrack', products.slice(0,8).map(cardHTML).join(''));
(function(){var ac=$('allCards');if(ac){var fc=ac.getAttribute('data-cat');var L=fc?products.filter(function(p){return p.cat===fc;}):products;ac.innerHTML=L.map(cardHTML).join('');}})();
fill('homePosts', posts.slice(0,4).map(postHTML).join(''));
fill('blogPosts', posts.map(postHTML).join(''));
function scrollTrack(id,dir){var e=$(id);if(e)e.scrollBy({left:dir*294,behavior:'smooth'});}

/* active nav by path */
(function(){var p=location.pathname;if(p.charAt(p.length-1)!=='/')p+='/';var links=document.querySelectorAll('nav.links a');for(var i=0;i<links.length;i++){var h=links[i].getAttribute('href')||'';if(h.charAt(0)==='/'&&h!=='/'&&p.indexOf(h)===0)links[i].setAttribute('aria-current','true');}})();

/* mobile menu */
var menu=$('menu'),burger=$('burger');
var navDropdowns=menu?Array.from(menu.querySelectorAll('.nav-dd')):[];
function resetSubmenus(){navDropdowns.forEach(function(d){d.classList.remove('submenu-open');var a=d.querySelector('a');if(a)a.setAttribute('aria-expanded','false');});}
function closeMenu(){if(menu)menu.classList.remove('open');if(burger)burger.setAttribute('aria-expanded','false');resetSubmenus();}
if(burger&&menu)burger.addEventListener('click',function(){resetSubmenus();var o=menu.classList.toggle('open');burger.setAttribute('aria-expanded',o?'true':'false');});
navDropdowns.forEach(function(d){var a=d.querySelector('a'),sub=d.querySelector('.dd');if(!a||!sub)return;a.setAttribute('aria-expanded','false');a.setAttribute('aria-haspopup','true');a.addEventListener('click',function(e){if(!window.matchMedia('(max-width:780px)').matches)return;e.preventDefault();var open=!d.classList.contains('submenu-open');resetSubmenus();d.classList.toggle('submenu-open',open);a.setAttribute('aria-expanded',open?'true':'false');});});
if(menu)menu.addEventListener('click',function(e){if(e.target.closest('.dd a')||e.target.closest('a')&&!e.target.closest('.nav-dd'))closeMenu();});
document.addEventListener('keydown',function(e){if(e.key==='Escape')closeMenu();});
window.addEventListener('resize',function(){if(!window.matchMedia('(max-width:780px)').matches)closeMenu();});
/* Explicit mobile disclosure state overrides legacy hover and auto-expanded rules. */
var mobileNavStyle=document.createElement('style');
mobileNavStyle.textContent='@media(max-width:780px){header.nav nav.links.open{top:100%;background:#f7f9fc!important;align-items:stretch;max-height:calc(100dvh - 76px);overflow-y:auto}header.nav nav.links .nav-dd{display:block;width:100%}header.nav nav.links .nav-dd .dd,header.nav nav.links .nav-dd:hover .dd,header.nav nav.links .nav-dd:focus-within .dd{display:none!important;position:static;min-width:0;box-shadow:none;border:0;padding:2px 0 6px 14px;background:#f7f9fc}header.nav nav.links .nav-dd.submenu-open .dd{display:block!important}header.nav nav.links a{display:block;text-align:left}header.nav nav.links .nav-dd>a::after{display:inline;content:"\\25BE";margin-left:8px}header.nav nav.links .nav-dd.submenu-open>a::after{content:"\\25B4"}}';
document.head.appendChild(mobileNavStyle);

/* product modal + secure checkout */
var curP=null;
function mediaHTML(p){if(p.video){return '<iframe src="'+p.video+'" title="'+p.title+' preview" allow="fullscreen" style="width:100%;height:100%;border:0;display:block;"></iframe>';}return coverHTML(p);}
function openProduct(i){var p=products[i];if(!p)return;curP=i;$('pmMedia').innerHTML=mediaHTML(p);$('pmCat').textContent=p.cat;$('pmTitle').textContent=p.title;$('pmPrice').innerHTML=(p.was?'<s>$'+p.was+'</s>':'')+'$'+p.price;$('pmDesc').textContent=p.desc;$('productModal').hidden=false;document.body.style.overflow='hidden';}
function closeProduct(){$('productModal').hidden=true;document.body.style.overflow='';}
function buyProduct(){var p=products[curP];if(p&&p.buyUrl){window.open(p.buyUrl,'_blank','noopener');}else{toast('Checkout opens as soon as this planner is published');}}

/* Header search + secure checkout launcher */
(function(){
  var checkoutByPath={
    '/planners/business-runway-burn-rate-os/':'https://buy.polar.sh/polar_cl_WG9ImbQPceF0e6KWEm83HYsNNqPQSVwzRHDsM4PlH0h',
    '/planners/cashflow-13-os/':'https://buy.polar.sh/polar_cl_5vct596bmMLA34N3zbTtCvRcfxeBnZjQuyMtk06IJFN',
    '/planners/agency-client-profitability-capacity-os/':'https://buy.polar.sh/polar_cl_Gx4ApkU4koLJbuvusojMVSmyfOqqEjTGkkRe90TV0KR',
    '/planners/renewguard-os/':'https://buy.polar.sh/polar_cl_qd5d2QXy5emSRzevZRavrLuRUK16vH12H716s19rF6S',
    '/planners/consignclear-os/':'https://buy.polar.sh/polar_cl_D85h1GBWaERI0fcegEhl8vY6snPNJmMpzA5Yp1Nvl1Y',
    '/planners/calibratrack-os/':'https://buy.polar.sh/polar_cl_Mkgrb6HYsSJ7vkQXD6d6kKrhaE4lL235OxATJ0QWGGM',
    '/planners/adhd-digital-planner/':'https://buy.polar.sh/polar_cl_le5cjYcPCBuMbje2Eol7ZrFw3kMLefDdiUVZF2lTFMS',
    '/planners/ai-student-planner/':'https://buy.polar.sh/polar_cl_l7wGLhCXODsUhcv88BY7IjI2IMouNPW4BUOdh0tfTRa',
    '/planners/batchtrace-os/':'https://buy.polar.sh/polar_cl_SplQ4BnMTDwB1YoZE5UNT7qYzQLB3Fkby3mqP3YQEMY',
    '/planners/boutique-business-planner/':'https://buy.polar.sh/polar_cl_CO8mXt7Ab8aYM2kccXirUTI4a1BWzGcF6TbFx2uw9OB',
    '/planners/caregiver-planner-aging-parents/':'https://buy.polar.sh/polar_cl_y97hHWsumJWw3ZWyAxJKfJsZtqIbhb3M3mZun3T5foJ',
    '/planners/content-marketing-planner/':'https://buy.polar.sh/polar_cl_56lsbzVx9DQaqUBAot4fNVuZRcNsHffSAhN8Y4EEEsg',
    '/planners/digital-homeschool-planner/':'https://buy.polar.sh/polar_cl_LMGTbcHUEl1VcR6tgXW7mr4pTknyjfrwekSXN01sVUV',
    '/planners/inventory-procurement-planner/':'https://buy.polar.sh/polar_cl_tMPiPWta5R773BRHnqicjiJaUBONiBoKPS7DD1KZ5dX',
    '/planners/offline-ai-business-copilot/':'https://buy.polar.sh/polar_cl_xqL0Mx8Vxk2IiMH9tENfft5QH6tZ4CQFLEPed24slVT',
    '/planners/owneros-core/':'https://buy.polar.sh/polar_cl_zNIc2hrZIsCWw83NWUZ7bWqEtlz9FMcsnXNxm1Np7Ub',
    '/planners/rentflow-os/':'https://buy.polar.sh/polar_cl_dPrYOPFXv04wbfBZDQ1gvEuwKQynkQicGRh091I6m6k',
    '/planners/repairbench-os/':'https://buy.polar.sh/polar_cl_LDfhqo384rYgSE1QMxqnNVTvf9jqYVQqYfUiL4Yx0Ps',
    '/planners/sales-management-system/':'https://buy.polar.sh/polar_cl_Mceh5y8KTYDhF2t5A1mLySmps5evEe1BRIecN2aE0dz',
    '/planners/small-business-planner-2026-2028/':'https://buy.polar.sh/polar_cl_7WUb0TgGBCv1JRqUwYsiuJZfyKS8US7dKJrhW4DXoKF',
    '/planners/vendorpulse-os/':'https://buy.polar.sh/polar_cl_MBJG9jLafpaZRIxWPco8gJKVNvcAyCwPJOBdI0eIqrG',
    '/planners/owner-pay-and-draw-planner/':'https://buy.polar.sh/polar_cl_7Kj6pyzi2GgCa95dWpONlSL5keK507atQcAP42i8cJx',
    '/planners/client-capacity-and-revenue-planner/':'https://buy.polar.sh/polar_cl_jpZU67Dy1J3INclC4aZmJUCHVPqbAhwq59EGk4K8m6S',
    '/planners/contribution-margin-and-product-mix-planner/':'https://buy.polar.sh/polar_cl_U9imgpiCVWX1uuWITaOh2Z8mO8lLMqNllNLuM2BApW7',
    '/planners/accounts-receivable-risk-and-collections-os/':'https://buy.polar.sh/polar_cl_otjNasxRxhT14I6GwqmmCrDYjvCJ9qCTv1JFp1z2pa9',
    '/planners/saas-expense-audit-os/':'https://buy.polar.sh/polar_cl_SHwJL6VlylLLOwOm7iZmAqCH376qXTWr0DhJd3LMIZm'
  };
  var escHtml=function(s){return String(s||'').replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];});};
  var modal=document.createElement('div');
  modal.className='nx-util';modal.hidden=true;
  modal.innerHTML='<div class="nx-util-bg"></div><section class="nx-util-card" role="dialog" aria-modal="true" aria-labelledby="nxUtilTitle"><button class="nx-util-x" type="button" aria-label="Close">&times;</button><div id="nxUtilBody"></div></section>';
  document.body.appendChild(modal);
  var style=document.createElement('style');
  style.textContent='.nx-util{position:fixed;inset:0;z-index:220;display:grid;place-items:start center;padding:9vh 20px 28px}.nx-util[hidden]{display:none}.nx-util-bg{position:absolute;inset:0;background:rgba(2,12,27,.7);backdrop-filter:blur(5px)}.nx-util-card{position:relative;width:min(720px,100%);max-height:82vh;overflow:auto;background:#fff;border:1px solid #dce5f0;border-radius:20px;box-shadow:0 36px 90px rgba(2,12,27,.32);padding:30px}.nx-util-x{position:absolute;right:14px;top:12px;width:38px;height:38px;border:1px solid #dce5f0;border-radius:50%;background:#fff;color:#52627a;font-size:25px;cursor:pointer}.nx-util h2{font-family:Inter,system-ui,sans-serif;margin:0 44px 8px;color:#0b1f3a;font-weight:800}.nx-util-lead{margin:0 0 20px;color:#52627a}.nx-search-input{width:100%;padding:14px 16px;border:1.5px solid #c7d4e4;border-radius:11px;font:inherit;outline:none}.nx-search-input:focus{border-color:#60a5fa;box-shadow:0 0 0 4px rgba(37,99,235,.11)}.nx-util-list{display:grid;gap:10px;margin-top:16px}.nx-util-item{display:flex;align-items:center;gap:14px;padding:13px;border:1px solid #dce5f0;border-radius:12px;background:#f8fafc}.nx-util-item img{width:56px;height:56px;border-radius:9px;object-fit:cover;background:#eaf0f7}.nx-util-copy{min-width:0;flex:1}.nx-util-copy b{display:block;color:#10213a;line-height:1.3}.nx-util-copy small{display:block;color:#64748b;margin-top:4px}.nx-util-go{display:inline-flex;align-items:center;justify-content:center;padding:10px 14px;border-radius:9px;background:#2563eb;color:#fff;font-weight:700;font-size:13px;white-space:nowrap}.nx-util-empty{padding:24px;text-align:center;color:#64748b}.nx-util-note{margin-top:18px;padding:12px 14px;border-radius:10px;background:#eff6ff;color:#334155;font-size:13px}@media(max-width:600px){.nx-util{padding:5vh 12px 20px}.nx-util-card{padding:24px 16px}.nx-util-item{align-items:flex-start;flex-wrap:wrap}.nx-util-go{width:100%}}';
  document.head.appendChild(style);
  var body=modal.querySelector('#nxUtilBody'),lastFocus=null;
  function closeUtil(){modal.hidden=true;document.body.style.overflow='';if(lastFocus)lastFocus.focus();}
  function openUtil(){lastFocus=document.activeElement;modal.hidden=false;document.body.style.overflow='hidden';}
  modal.querySelector('.nx-util-bg').addEventListener('click',closeUtil);modal.querySelector('.nx-util-x').addEventListener('click',closeUtil);
  document.addEventListener('keydown',function(e){if(e.key==='Escape'&&!modal.hidden)closeUtil();});
  function productForPath(path){for(var i=0;i<products.length;i++)if(products[i].url===path)return products[i];return null;}
  function searchRows(q){
    q=(q||'').toLowerCase().trim();if(!q)return [];
    var words=q.split(/\s+/).filter(Boolean),rows=[];
    products.forEach(function(p){var hay=(p.title+' '+p.cat+' '+(p.desc||'')).toLowerCase(),score=0;words.forEach(function(w){if(hay.indexOf(w)>-1)score++;});if(score)rows.push({title:p.title,meta:p.cat+' · $'+Number(p.price).toFixed(2),url:p.url,img:p.img,score:score*10+2+(p.title.toLowerCase().indexOf(q)>-1?5:0)});});
    posts.forEach(function(p){var hay=(p.title+' '+(p.excerpt||'')+' '+(p.tag||'')).toLowerCase(),score=0;words.forEach(function(w){if(hay.indexOf(w)>-1)score++;});if(score)rows.push({title:p.title,meta:(p.tag||'Journal')+' · '+(p.date||''),url:p.url,img:p.img,score:score*10+(p.title.toLowerCase().indexOf(q)>-1?5:0)});});
    (siteIndex||[]).forEach(function(p){var hay=(p.title+' '+(p.desc||'')).toLowerCase(),score=0;words.forEach(function(w){if(hay.indexOf(w)>-1)score++;});if(score)rows.push({title:p.title,meta:p.kind,url:p.url,img:p.img,score:score*10+(p.kind==='Free planner'?1:0)+(p.title.toLowerCase().indexOf(q)>-1?5:0)});});
    return rows.sort(function(a,b){return b.score-a.score;}).slice(0,10);
  }
  function renderSearch(q){var rows=searchRows(q),list=body.querySelector('.nx-util-list');if(!list)return;list.innerHTML=rows.length?rows.map(function(r){return '<div class="nx-util-item"><img src="'+escHtml(r.img)+'" alt=""><div class="nx-util-copy"><b>'+escHtml(r.title)+'</b><small>'+escHtml(r.meta)+'</small></div><a class="nx-util-go" href="'+escHtml(r.url)+'">View</a></div>';}).join(''):'<div class="nx-util-empty">'+(q?'No matching products or guides found.':'Start typing to search products and guides.')+'</div>';}
  var siteIndex=null,siteIndexLoading=false;
  function loadSiteIndex(done){if(siteIndex||siteIndexLoading||!window.fetch)return;siteIndexLoading=true;fetch('/assets/search-index.json').then(function(r){return r.ok?r.json():[];}).then(function(d){siteIndex=Array.isArray(d)?d:[];done();}).catch(function(){siteIndex=[];});}
  function openSearch(){body.innerHTML='<h2 id="nxUtilTitle">Search NexalyPlanner</h2><p class="nx-util-lead">Find products, free planners and practical guides.</p><input class="nx-search-input" type="search" aria-label="Search products and guides" placeholder="Try “inventory”, “student” or “homeschool”"><div class="nx-util-list"><div class="nx-util-empty">Start typing to search products and guides.</div></div>';openUtil();var input=body.querySelector('input');input.addEventListener('input',function(){renderSearch(input.value);});loadSiteIndex(function(){if(input.value)renderSearch(input.value);});input.focus();}
  function checkoutRows(){var current=productForPath(location.pathname),list=current?(checkoutByPath[current.url]?[current]:[]):products.filter(function(p){return checkoutByPath[p.url];});return list.map(function(p){return '<div class="nx-util-item"><img src="'+escHtml(p.img)+'" alt=""><div class="nx-util-copy"><b>'+escHtml(p.title)+'</b><small>One-time purchase · $'+Number(p.price).toFixed(2)+'</small></div><a class="nx-util-go" href="'+checkoutByPath[p.url]+'" target="_blank" rel="noopener">Checkout</a></div>';}).join('');}
  function openCheckout(){var current=productForPath(location.pathname);body.innerHTML='<h2 id="nxUtilTitle">Secure checkout</h2><p class="nx-util-lead">'+(current?(checkoutByPath[current.url]?'Continue with this product on secure checkout.':'Checkout for this product is coming soon. You can explore the working preview and browse available products.'): 'Choose an available product to continue to secure checkout.')+'</p><div class="nx-util-list">'+checkoutRows()+'</div>'+(current&&!checkoutByPath[current.url]?'<p><a href="/planners/">Browse all products</a></p>':'<div class="nx-util-note">Digital download · one-time payment · no subscription</div>');openUtil();}
  function wire(){document.querySelectorAll('button[aria-label="Search"]').forEach(function(b){b.removeAttribute('onclick');b.addEventListener('click',openSearch);});document.querySelectorAll('button[aria-label="Cart"]').forEach(function(b){b.removeAttribute('onclick');b.setAttribute('aria-label','Cart and checkout');b.addEventListener('click',openCheckout);var badge=b.querySelector('.cart-badge');if(badge)badge.textContent=(function(p){return p&&checkoutByPath[p.url]?'1':'0'})(productForPath(location.pathname));});}
  wire();window.openSiteSearch=openSearch;window.openSiteCheckout=openCheckout;
})();
document.addEventListener('click',function(e){var c=e.target.closest('.pcard[data-idx]');if(c)openProduct(+c.dataset.idx);});
document.addEventListener('keydown',function(e){if(e.key==='Escape')closeProduct();if(e.key==='Enter'||e.key===' '){var c=e.target.closest('.pcard[data-idx]');if(c){e.preventDefault();openProduct(+c.dataset.idx);}}});

/* toast + forms */
var tt;function toast(m){var t=$('toast');if(!t)return;t.innerHTML=m;t.classList.add('show');clearTimeout(tt);tt=setTimeout(function(){t.classList.remove('show');},3200);}
function subscribeNews(e){e.preventDefault();toast('For planner news, visit the Journal or follow our social channels.');return false;}
function sendContact(e){
  e.preventDefault();
  if(e.target&&typeof e.target.reportValidity==='function'&&!e.target.reportValidity())return false;
  var n=($('cName').value||'').trim(),em=($('cEmail').value||'').trim(),message=($('cMsg').value||'').trim();
  if(!n||!em||!message)return false;
  var body='Name: '+n+'\nReply email: '+em+'\n\n'+message;
  location.href='mailto:info@nexalyplanner.com?subject='+encodeURIComponent('NexalyPlanner enquiry')+'&body='+encodeURIComponent(body);
  toast('Send the draft in your email app. If no app opens, email info@nexalyplanner.com. Your text stays on this page.');
  return false;
}

/* reveal */
function runReveal(){var els=document.querySelectorAll('.reveal:not(.seen)');for(var i=0;i<els.length;i++){if(els[i].getBoundingClientRect().top<window.innerHeight*0.92)els[i].classList.add('seen');}}
if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(en){if(en.isIntersecting){en.target.classList.add('seen');io.unobserve(en.target);}});},{threshold:0.12});var rv=document.querySelectorAll('.reveal');for(var k=0;k<rv.length;k++)io.observe(rv[k]);}
window.addEventListener('scroll',runReveal,{passive:true});
window.addEventListener('load',runReveal);
runReveal();

/* ===== NexalyPlanner AI Assistant (auto-injected, appears on every page) ===== */
/* ============================================================
   NexalyPlanner AI Assistant  (auto · multilingual · human)
   - Appears on every page (loaded via main.js)
   - Reads the LIVE products[] and posts[] arrays, so it always
     knows new products/blogs with zero manual feeding.
   - Talks to a free Cloudflare Worker (set WORKER_URL below).
   - If the Worker isn't set yet, it still helps in "local" mode.
   ============================================================ */
(function () {
  if (window.__nexlyAI) return; window.__nexlyAI = 1;

  /* ---------- 1) CONFIG — paste your Worker URL after setup ---------- */
  var WORKER_URL = "PASTE-YOUR-CLOUDFLARE-WORKER-URL-HERE"; // e.g. https://nexaly-ai.yourname.workers.dev
  var CFG = {
    title: "Nexaly Assistant",
    subtitle: "Here to help — ask me anything",
    accent: "#c06a3f",
    dark: "#2c2117",
    greeting: "Hi! 👋 I'm the Nexaly assistant. I can help you find the right planner or business app, explain how they work, or answer any question. What are you looking for today?"
  };

  /* ---------- 2) Static company knowledge (rarely changes) ---------- */
  var KNOWLEDGE =
    "About NexalyPlanner (nexalyplanner.com): an online store selling two kinds of digital products — (1) Digital Planners and (2) Business Operating Systems. " +
    "Every product is an interactive HTML app you open in your web browser. Key facts true for all products: works fully OFFLINE; ONE-TIME purchase (no monthly subscription); your data stays PRIVATE on your own device (no account/login needed); INSTANT digital download (a ZIP with the app + a quick-start guide + license); many support 7 languages including Arabic and light & dark mode; you can print or export reports (PDF/CSV, some to Word/Excel) and save your own backups. " +
    "To buy: open a product's page and click the Buy button. Nothing is shipped (digital only). " +
    "Helpful pages: all products /planners/, Digital Planners /planners/digital-planners/, Business Operating Systems /planners/business-operating-systems/, FAQ /faq/, Refund policy /refund/, Contact /contact/, Journal (guides) /journal/.";

  /* ---------- 3) Live catalogue from the site's own data ---------- */
  function catalogue() {
    var out = "CURRENT PRODUCTS (auto-updated from the live site):\n";
    try {
      (window.products || (typeof products !== "undefined" ? products : [])).forEach(function (p) {
        if (p && p.url) out += "• " + p.title + " — category: " + (p.cat || "") + " — $" + p.price +
          " — " + (p.desc || "") + " — https://nexalyplanner.com" + p.url + "\n";
      });
    } catch (e) {}
    out += "\nGUIDES / BLOG:\n";
    try {
      (window.posts || (typeof posts !== "undefined" ? posts : [])).forEach(function (p) {
        var t = p.title || ""; var u = p.url || "";
        if (t) out += "• " + t + " — https://nexalyplanner.com" + u + "\n";
      });
    } catch (e) {}
    return out;
  }

  /* ---------- 4) Local fallback (works with no Worker) ---------- */
  function prods() { try { return (window.products || (typeof products !== "undefined" ? products : [])).filter(function (p) { return p && p.url; }); } catch (e) { return []; } }
  function localAnswer(q) {
    q = (q || "").toLowerCase();
    if (/^(hi|hello|hey|salam|assalam|hola|bonjour)\b/.test(q)) return CFG.greeting;
    var faq = [
      [/subscri|monthly|recurring/, "Great news — there are no subscriptions. Every product is a one-time purchase you keep forever. 🙂"],
      [/offline|internet|wifi/, "Yes! All our products work fully offline in your browser. Once downloaded, you don't need the internet, and your data stays on your device."],
      [/refund|return|money back/, "You can read our refund policy here: https://nexalyplanner.com/refund/ . Since everything is an instant digital download, please check it before buying."],
      [/download|install|how do i get|after (i )?(buy|pay)/, "After you buy, you get an instant download — a ZIP file with the app plus a quick-start guide. Just unzip and open the HTML file in your browser. No installation needed."],
      [/language|arabic|spanish|french/, "Many of our products support 7 languages (including Arabic, with right-to-left support) and light & dark mode."],
      [/price|cost|how much/, "Prices vary by product (a one-time payment). Tell me what you need and I'll share the exact price and a link."],
      [/private|data|secure|safe/, "Your data stays private on your own device — there's no account and nothing is uploaded to a cloud."],
      [/contact|support|email|help/, "You can reach the team here: https://nexalyplanner.com/contact/ . I'm happy to help right now too!"]
    ];
    for (var i = 0; i < faq.length; i++) if (faq[i][0].test(q)) return faq[i][1];
    // product search
    var words = q.split(/[^a-z0-9]+/).filter(function (w) { return w.length > 2; });
    var hits = prods().map(function (p) {
      var hay = (p.title + " " + p.cat + " " + (p.desc || "")).toLowerCase(); var s = 0;
      words.forEach(function (w) { if (hay.indexOf(w) > -1) s++; });
      return { p: p, s: s };
    }).filter(function (x) { return x.s > 0; }).sort(function (a, b) { return b.s - a.s; }).slice(0, 3);
    if (hits.length) {
      var r = "Here are a few that might fit:\n";
      hits.forEach(function (h) { r += "\n• **" + h.p.title + "** — $" + h.p.price + "\n  https://nexalyplanner.com" + h.p.url; });
      r += "\n\nWant more detail on any of these?";
      return r;
    }
    return "I can help you find the right digital planner or business app. You can browse everything here: https://nexalyplanner.com/planners/ — or tell me what you're trying to do (e.g. \"homeschool\", \"repair shop\", \"student\", \"inventory\") and I'll point you to the best one.";
  }

  /* ---------- 5) Ask the AI (Worker) with local fallback ---------- */
  var history = []; // {role, content}
  function ask(userText, cb) {
    history.push({ role: "user", content: userText });
    var configured = WORKER_URL && WORKER_URL.indexOf("PASTE-") === -1;
    if (!configured) { var a = localAnswer(userText); history.push({ role: "assistant", content: a }); cb(a); return; }
    fetch(WORKER_URL, {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ messages: history.slice(-12), catalogue: KNOWLEDGE + "\n\n" + catalogue() })
    }).then(function (r) { return r.json(); }).then(function (d) {
      var a = (d && d.reply) ? d.reply : localAnswer(userText);
      history.push({ role: "assistant", content: a }); cb(a);
    }).catch(function () { var a = localAnswer(userText); history.push({ role: "assistant", content: a }); cb(a); });
  }

  /* ---------- 6) UI ---------- */
  var css = "" +
    ".nx-btn{position:fixed;right:20px;bottom:20px;width:60px;height:60px;border-radius:50%;background:" + CFG.accent + ";color:#fff;border:0;cursor:pointer;box-shadow:0 10px 30px -8px rgba(44,33,23,.5);z-index:99998;display:flex;align-items:center;justify-content:center}" +
    ".nx-btn svg{width:28px;height:28px}" +
    ".nx-panel{position:fixed;right:20px;bottom:92px;width:370px;max-width:calc(100vw - 32px);height:560px;max-height:calc(100vh - 120px);background:#fff;border:1px solid #e6ddc9;border-radius:18px;box-shadow:0 24px 60px -18px rgba(44,33,23,.45);z-index:99999;display:none;flex-direction:column;overflow:hidden;font-family:'Inter',system-ui,sans-serif}" +
    ".nx-panel.on{display:flex}" +
    ".nx-head{background:" + CFG.dark + ";color:#fff;padding:14px 16px}" +
    ".nx-head b{font-family:'Fraunces',serif;font-size:1.05rem;display:block}" +
    ".nx-head small{opacity:.8;font-size:.8rem}" +
    ".nx-head .nx-x{position:absolute;top:12px;right:14px;background:none;border:0;color:#fff;font-size:1.3rem;cursor:pointer;opacity:.85}" +
    ".nx-msgs{flex:1;overflow-y:auto;padding:16px;background:#fbf6ec;display:flex;flex-direction:column;gap:10px}" +
    ".nx-m{max-width:85%;padding:10px 13px;border-radius:14px;font-size:.92rem;line-height:1.5;white-space:pre-wrap;word-wrap:break-word}" +
    ".nx-m a{color:" + CFG.accent + ";font-weight:600}" +
    ".nx-bot{background:#fff;border:1px solid #ece3d0;color:#2c2117;align-self:flex-start;border-bottom-left-radius:4px}" +
    ".nx-user{background:" + CFG.accent + ";color:#fff;align-self:flex-end;border-bottom-right-radius:4px}" +
    ".nx-typing{align-self:flex-start;color:#8a7a5f;font-size:.85rem;padding:4px 6px}" +
    ".nx-in{display:flex;gap:8px;padding:12px;border-top:1px solid #eee;background:#fff}" +
    ".nx-in input{flex:1;border:1px solid #e0d6c0;border-radius:10px;padding:11px 12px;font-size:.92rem;outline:none;font-family:inherit}" +
    ".nx-in button{background:" + CFG.accent + ";color:#fff;border:0;border-radius:10px;padding:0 15px;cursor:pointer;font-weight:600}" +
    ".nx-foot{font-size:.68rem;color:#b3a versa;text-align:center;color:#a99;padding:0 0 8px;background:#fff}";
  var st = document.createElement("style"); st.textContent = css.replace('#b3a versa','#a99'); document.head.appendChild(st);

  function el(tag, cls, html) { var e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; }
  function esc(s) { return (s || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;"); }
  function fmt(s) {
    s = esc(s);
    s = s.replace(/\*\*(.+?)\*\*/g, "<b>$1</b>");
    s = s.replace(/(https?:\/\/[^\s<]+)/g, '<a href="$1" target="_blank" rel="noopener">$1</a>');
    return s;
  }

  var btn = el("button", "nx-btn");
  btn.setAttribute("aria-label", "Chat with Nexaly Assistant");
  btn.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 11.5a8.38 8.38 0 0 1-8.5 8.5 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7A8.38 8.38 0 0 1 4 11.5 8.5 8.5 0 0 1 12.5 3 8.5 8.5 0 0 1 21 11.5z"/></svg>';
  var panel = el("div", "nx-panel");
  panel.innerHTML =
    '<div class="nx-head" style="position:relative"><b>' + CFG.title + '</b><small>' + CFG.subtitle + '</small><button class="nx-x" aria-label="Close">&times;</button></div>' +
    '<div class="nx-msgs" id="nxMsgs"></div>' +
    '<div class="nx-foot">Nexaly Assistant · answers may occasionally be imperfect</div>' +
    '<div class="nx-in"><input id="nxIn" type="text" placeholder="Type your message…" autocomplete="off"><button id="nxSend">Send</button></div>';
  document.body.appendChild(btn); document.body.appendChild(panel);

  var msgs = panel.querySelector("#nxMsgs");
  function add(text, who) { var m = el("div", "nx-m " + (who === "user" ? "nx-user" : "nx-bot"), fmt(text)); msgs.appendChild(m); msgs.scrollTop = msgs.scrollHeight; return m; }
  var greeted = false;
  function openP() { panel.classList.add("on"); if (!greeted) { greeted = true; add(CFG.greeting, "bot"); } panel.querySelector("#nxIn").focus(); }
  function closeP() { panel.classList.remove("on"); }
  btn.addEventListener("click", function () { panel.classList.contains("on") ? closeP() : openP(); });
  panel.querySelector(".nx-x").addEventListener("click", closeP);

  function send() {
    var inp = panel.querySelector("#nxIn"); var t = inp.value.trim(); if (!t) return;
    inp.value = ""; add(t, "user");
    var typing = el("div", "nx-typing", "typing…"); msgs.appendChild(typing); msgs.scrollTop = msgs.scrollHeight;
    ask(t, function (reply) { typing.remove(); add(reply, "bot"); });
  }
  panel.querySelector("#nxSend").addEventListener("click", send);
  panel.querySelector("#nxIn").addEventListener("keydown", function (e) { if (e.key === "Enter") send(); });
})();

/* Load optional website analytics separately from storefront behavior. */
(function () {
  var script = document.createElement('script'); script.async = true;
  script.src = '/assets/js/analytics.js?v=8298d352a643';
  document.head.appendChild(script);
}());
