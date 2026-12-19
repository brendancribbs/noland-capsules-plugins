import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';

test('claude/remote-connector/LISTING.md accurately describes both Stripe Checkout and prepaid-key deduction', () => {
  const listing = fs.readFileSync(new URL('../claude/remote-connector/LISTING.md', import.meta.url), 'utf8');
  assert.doesNotMatch(listing, /\b(?:a human|a person) always completes payment\b/i);
  assert.doesNotMatch(listing, /`buy_capsule` \(returns a Stripe Checkout link; a human completes payment\)/i);
  assert.match(listing, /without a prepaid credits key, returns a Stripe Checkout (?:link|URL) and a person completes payment/i);
  assert.match(listing, /with a prepaid credits key, (?:deducts the capsule price|the capsule price is deducted) from that balance immediately and returns a download link|with a prepaid credits key, the capsule price is deducted from that balance immediately and a download link is returned/i);
});
