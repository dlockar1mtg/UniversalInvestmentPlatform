// Used by tests/delivery/test_homestead_allocation.py. Synthetic holdings only.
// Runs the Homestead's paidByClass() and allocationPlan() and prints the results as JSON.
const fs = require("fs");
const src = fs.readFileSync(process.argv[2], "utf8");
const start = src.indexOf("const ALLOC=[");
const end = src.indexOf("function allocationSection(){");
const num = v => (v === null || v === undefined || v === "" || isNaN(Number(v))) ? null : Number(v);
const make = new Function("num", src.slice(start, end) + "\nreturn {paidByClass, allocationPlan};");
const { paidByClass, allocationPlan } = make(num);
const d = {
  portfolio: { positions: [
    { domain_id: "mtg", quantity: "3", cost_basis: "3000" },
    { domain_id: "crypto", quantity: "0", cost_basis: "0" },                       // sold: not counted
    { domain_id: "metals", asset_subclass: "cash_proxy", quantity: "1", cost_basis: "50" }, // T-bills: cash, not a class
    { domain_id: "metals", quantity: "2", cost_basis: "100" },
  ] },
  manualHoldings: { items: [
    { asset_type: "MTG_SEALED", shares: "1", cost_basis: "500" },
    { asset_type: "POKEMON_SEALED", shares: "4", cost_basis: "1000" },
    { asset_type: "POKEMON_SEALED", shares: "0", cost_basis: "0" },
    { asset_type: "ETF", shares: "0", cost_basis: "0" },
  ] },
  mtgSingles: { basis_for_totals: "1000" },
};
const targets = { mtg: 0.225, pokemon: 0.225, etf: 0.225, crypto: 0.225, metals: 0.10 };
const rows = [
  { month: "2026-12", investment_contribution: 0 },
  { month: "2027-01", investment_contribution: 4000 },
  { month: "2027-02", investment_contribution: 1500 },
  { month: "2027-03", investment_contribution: 1500 },
  { month: "2027-04", investment_contribution: 1500 },
  { month: "2027-05", investment_contribution: 2500 },
  { month: "2027-06", investment_contribution: 2500 },
  { month: "2027-07", investment_contribution: 2500 },
];
const withSingles = paidByClass(d, {});
const noSingles = paidByClass(d, { allocation_mtg_singles: false });
console.log(JSON.stringify({
  withSingles, noSingles,
  plan: allocationPlan(withSingles, targets, rows, "2026-12"),
  balancedAlready: allocationPlan({ mtg: 225, pokemon: 225, etf: 225, crypto: 225, metals: 100 }, targets, rows, "2026-12"),
}));
