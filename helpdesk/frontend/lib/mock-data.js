import { formatRelativeTime } from "@/lib/utils";

const PRIORITY_ORDER = ["urgent", "high", "medium", "low"];
const STATUS_ORDER = ["open", "pending", "resolved"];
const AGENTS = ["Maya Patel", "Jamal Reed", "Sofia Kim", "Noah Chen", "Iris Flores"];
const CUSTOMERS = [
  { id: "CUS-1001", name: "Aster Labs", email: "ops@asterlabs.com", organization: "Aster Labs", lastActivity: "12m ago" },
  { id: "CUS-1002", name: "Northwind Retail", email: "support@northwind.io", organization: "Northwind", lastActivity: "32m ago" },
  { id: "CUS-1003", name: "Bluepeak Telecom", email: "it@bluepeak.com", organization: "Bluepeak", lastActivity: "1h ago" },
  { id: "CUS-1004", name: "Coda Health", email: "help@codahealth.org", organization: "Coda Health", lastActivity: "2h ago" },
  { id: "CUS-1005", name: "TransitForge", email: "service@transitforge.com", organization: "TransitForge", lastActivity: "5h ago" },
  { id: "CUS-1006", name: "Novus Energy", email: "noc@novus.energy", organization: "Novus Energy", lastActivity: "9h ago" },
  { id: "CUS-1007", name: "Bitlane", email: "platform@bitlane.dev", organization: "Bitlane", lastActivity: "1d ago" },
  { id: "CUS-1008", name: "Pioneer Schools", email: "admin@pioneer.edu", organization: "Pioneer Schools", lastActivity: "2d ago" }
];

const CATEGORIES = ["Billing", "Authentication", "Integrations", "Performance", "Mobile", "Account Access"];

const TAGS = ["urgent", "vip", "bug", "billing", "onboarding", "api", "escalated", "sla-risk"];

const conversations = [
  "Customer requested update on invoice issue",
  "Agent posted troubleshooting steps",
  "Internal note added for escalation",
  "Automation assigned ticket to Tier-2",
  "SLA warning fired for first response"
];

export const dashboardKpis = [
  { label: "Open Tickets", value: "1,248", trend: "+8.4%", comparison: "vs last 7 days", tone: "warning" },
  { label: "Pending Tickets", value: "392", trend: "-3.1%", comparison: "vs last 7 days", tone: "success" },
  { label: "SLA Risk Tickets", value: "86", trend: "+12.6%", comparison: "vs last 7 days", tone: "danger" },
  { label: "Resolved Today", value: "214", trend: "+9.8%", comparison: "vs yesterday", tone: "success" }
];

export const ticketTrend = {
  labels: ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
  created: [142, 156, 171, 184, 179, 133, 118],
  resolved: [120, 128, 152, 163, 170, 146, 130]
};

export const priorityDistribution = [
  { label: "Urgent", value: 86 },
  { label: "High", value: 266 },
  { label: "Medium", value: 590 },
  { label: "Low", value: 306 }
];

export const categoryDistribution = [
  { label: "Billing", value: 24, color: "#2563EB" },
  { label: "Authentication", value: 18, color: "#10B981" },
  { label: "Integrations", value: 17, color: "#F59E0B" },
  { label: "Performance", value: 14, color: "#EF4444" },
  { label: "Mobile", value: 15, color: "#0EA5E9" },
  { label: "Account Access", value: 12, color: "#334155" }
];

export const agentPerformance = [
  { name: "Maya Patel", resolved: 154, avgResolution: "3h 26m", slaCompliance: "96.4%" },
  { name: "Jamal Reed", resolved: 143, avgResolution: "4h 02m", slaCompliance: "93.1%" },
  { name: "Sofia Kim", resolved: 137, avgResolution: "3h 51m", slaCompliance: "94.8%" },
  { name: "Noah Chen", resolved: 122, avgResolution: "4h 24m", slaCompliance: "92.7%" },
  { name: "Iris Flores", resolved: 118, avgResolution: "4h 13m", slaCompliance: "95.6%" }
];

export const tickets = Array.from({ length: 48 }, (_, idx) => {
  const id = 4200 + idx;
  const priority = PRIORITY_ORDER[idx % PRIORITY_ORDER.length];
  const status = STATUS_ORDER[idx % STATUS_ORDER.length];
  const assignee = AGENTS[idx % AGENTS.length];
  const customer = CUSTOMERS[idx % CUSTOMERS.length];
  const category = CATEGORIES[idx % CATEGORIES.length];
  const updatedMinutesAgo = 12 + idx * 9;
  const slaMinutes = Math.max(18 - (idx % 12), 1) * 15;
  const slaRisk = priority === "urgent" || slaMinutes <= 60;

  return {
    id: `TCK-${id}`,
    numericId: id,
    subject: `${category} issue affecting ${customer.organization}`,
    customer: customer.name,
    customerId: customer.id,
    priority,
    status,
    assignee,
    category,
    lastUpdatedMinutesAgo: updatedMinutesAgo,
    lastUpdated: formatRelativeTime(updatedMinutesAgo),
    slaTimer: `${Math.floor(slaMinutes / 60)}h ${slaMinutes % 60}m`,
    slaStatus: slaRisk ? "at-risk" : "on-track",
    tags: [TAGS[idx % TAGS.length], TAGS[(idx + 3) % TAGS.length]]
  };
});

export const recentTickets = tickets.slice(0, 10);

export const automationRules = [
  {
    id: "AUT-301",
    name: "Urgent Priority Escalation",
    trigger: "Ticket priority equals urgent",
    conditions: ["Status equals open"],
    actions: ["Assign to Tier-2 support", "Send Slack notification", "Add urgent tag"],
    status: "active"
  },
  {
    id: "AUT-302",
    name: "VIP Fast Track",
    trigger: "Customer tag contains vip",
    conditions: ["First response pending"],
    actions: ["Set SLA to urgent policy", "Notify on-call agent"],
    status: "active"
  },
  {
    id: "AUT-303",
    name: "Idle Pending Reminder",
    trigger: "Ticket status equals pending",
    conditions: ["No update for 12 hours"],
    actions: ["Email customer update prompt", "Add follow-up tag"],
    status: "draft"
  }
];

export const slaPolicies = [
  { priority: "Urgent", firstResponse: "30 minutes", resolution: "2 hours", escalation: ["Notify agent", "Notify manager", "Escalate ticket"] },
  { priority: "High", firstResponse: "2 hours", resolution: "8 hours", escalation: ["Notify agent", "Escalate ticket"] },
  { priority: "Medium", firstResponse: "6 hours", resolution: "24 hours", escalation: ["Notify agent"] },
  { priority: "Low", firstResponse: "12 hours", resolution: "48 hours", escalation: ["Queue review"] }
];

export const customers = CUSTOMERS.map((customer, idx) => ({
  ...customer,
  totalTickets: 24 + idx * 3,
  csat: `${90 + (idx % 7)}%`,
  metadata: {
    tier: idx < 2 ? "Enterprise" : idx < 5 ? "Business" : "Standard",
    region: idx % 2 === 0 ? "North America" : "EMEA",
    renewalDate: `2026-0${(idx % 6) + 4}-15`
  }
}));

export const reportTypes = [
  {
    key: "ticket-performance",
    title: "Ticket Performance",
    description: "Volume, backlog, and resolution throughput trends.",
    formats: ["CSV", "PDF", "Scheduled"]
  },
  {
    key: "agent-productivity",
    title: "Agent Productivity",
    description: "Resolved count, response quality, and handle time by agent.",
    formats: ["CSV", "PDF", "Scheduled"]
  },
  {
    key: "sla-compliance",
    title: "SLA Compliance",
    description: "Breaches, at-risk tickets, and escalation outcomes.",
    formats: ["CSV", "PDF", "Scheduled"]
  },
  {
    key: "customer-satisfaction",
    title: "Customer Satisfaction",
    description: "CSAT score trends and sentiment by category.",
    formats: ["CSV", "PDF", "Scheduled"]
  }
];

export const analyticsSnapshots = {
  ticketVolume: [129, 141, 136, 155, 168, 172, 164, 180, 176, 182, 171, 165],
  avgResolutionHours: [6.2, 5.8, 5.5, 5.1, 5.3, 4.9, 4.7, 4.8, 4.6, 4.4, 4.3, 4.2],
  csat: [86, 88, 89, 90, 91, 92, 91, 93, 92, 94, 94, 95],
  topCategories: categoryDistribution,
  leaderboard: agentPerformance
};

export function getTicketById(id) {
  const found = tickets.find((ticket) => ticket.id === id || String(ticket.numericId) === String(id));
  if (!found) {
    return null;
  }

  const customer = customers.find((entry) => entry.id === found.customerId) || customers[0];

  return {
    ...found,
    description:
      "Customer reports recurring issues in production. Investigation points to inconsistent API responses across the integration gateway. Requested impact review and immediate workaround.",
    customerProfile: customer,
    previousTickets: tickets.filter((ticket) => ticket.customerId === found.customerId).slice(0, 4),
    conversation: [
      {
        id: `${found.id}-msg-1`,
        type: "customer",
        sender: customer.name,
        timestamp: "Today 09:12",
        content: "We are seeing repeated failures when syncing tickets through the API. This started 45 minutes ago.",
        attachments: ["error-log-0908.txt"]
      },
      {
        id: `${found.id}-msg-2`,
        type: "agent",
        sender: found.assignee,
        timestamp: "Today 09:19",
        content: "Thanks for reporting this. I have started an investigation with our integration team and will share updates every 30 minutes.",
        attachments: []
      },
      {
        id: `${found.id}-msg-3`,
        type: "internal",
        sender: "Automation Bot",
        timestamp: "Today 09:22",
        content: "Auto-tagged with sla-risk based on priority and response timer.",
        attachments: []
      },
      {
        id: `${found.id}-msg-4`,
        type: "event",
        sender: "Workflow Engine",
        timestamp: "Today 09:24",
        content: "Trigger fired: Urgent Priority Escalation. Ticket assigned to Tier-2 support.",
        attachments: []
      }
    ]
  };
}

export function searchCommandItems(query) {
  const normalized = String(query || "")
    .toLowerCase()
    .trim();
  const includes = (value) => value.toLowerCase().includes(normalized);

  const ticketHits = tickets
    .filter((ticket) => !normalized || includes(ticket.id) || includes(ticket.subject) || includes(ticket.customer))
    .slice(0, 5)
    .map((ticket) => ({ id: ticket.id, type: "ticket", title: ticket.subject, subtitle: `${ticket.id} • ${ticket.customer}` }));

  const customerHits = customers
    .filter((customer) => !normalized || includes(customer.name) || includes(customer.organization) || includes(customer.email))
    .slice(0, 5)
    .map((customer) => ({
      id: customer.id,
      type: "customer",
      title: customer.name,
      subtitle: `${customer.organization} • ${customer.email}`
    }));

  const tagHits = TAGS.filter((tag) => !normalized || includes(tag))
    .slice(0, 5)
    .map((tag) => ({ id: tag, type: "tag", title: tag, subtitle: "Tag" }));

  const conversationHits = conversations
    .filter((item) => !normalized || includes(item))
    .slice(0, 5)
    .map((item, index) => ({ id: `convo-${index}`, type: "conversation", title: item, subtitle: "Conversation snippet" }));

  return {
    tickets: ticketHits,
    customers: customerHits,
    tags: tagHits,
    conversations: conversationHits
  };
}
