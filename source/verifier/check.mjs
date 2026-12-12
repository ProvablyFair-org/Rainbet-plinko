// A separate implementation using the UI tables, a static wheel and integer counts.
// Only Node built-ins are used. Archived site code is never imported or evaluated.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash, createHmac} from 'node:crypto';

const root = new URL('../../', import.meta.url);
const read = path => readFileSync(new URL(path, root), 'utf8');
const json = path => JSON.parse(read(path));
const lines = path => read(path).trimEnd().split('\n').map(x => JSON.parse(x));
const boards = json('raw/ui-tables.json').tables;
const source = read('raw/game-code/095qsbg782oet.js.txt');
const factors = [...source.matchAll(/\{multiplier:(\d+),percent:([\d.]+)\}/g)];
const wheel = factors.map(([,award,pct]) => [Number(award), units(pct, 6)]);
const total = wheel.reduce((sum, [,w]) => sum + w, 0);
assert.equal(boards.length, 36);
assert.equal(wheel.length, 30);
assert.equal(total, 100_000_000);

function units(value, places) {
  const [whole, fraction = ''] = String(value).split('.');
  assert.match(whole, /^\d*$/);
  assert.match(fraction, /^\d*$/);
  assert.ok(fraction.length <= places);
  const scaled = Number(whole + fraction.padEnd(places, '0'));
  assert.ok(Number.isSafeInteger(scaled));
  return scaled;
}

function equalRatio(actual, numerator, denominator) {
  const [n, d = 1n] = actual.split('/').map(BigInt);
  assert.ok(d > 0n && denominator > 0n);
  assert.equal(n * denominator, numerator * d, 'Exact returns differ');
}

function checkMath() {
  const saved = json('analysis/returns.json');
  const config = json('normalized/configurations.json');
  assert.equal(config.boards.length, 36);
  assert.deepEqual(config.wheel.map(s => [s.multiplier, units(s.percent, 6)]), wheel);
  assert.equal(saved.results.length, 36);
  const wheelSum = wheel.reduce((x, [w, weight]) => x + BigInt(w * weight), 0n);
  equalRatio(saved.wheel_mean_exact, wheelSum, BigInt(total));
  const seen = new Set(), below = [], unlimitedBelow = [];
  for (const {risk, rows, payouts} of boards) {
    const mode = risk.toLowerCase(), key = mode + '/' + rows;
    assert.ok(!seen.has(key) && rows >= 8 && rows <= 16);
    seen.add(key);
    const match = item => item.risk === mode && item.rows === rows;
    const result = saved.results.find(match);
    assert.deepEqual(config.boards.find(match).multipliers, payouts.map(v => v ?? -1));
    // Pascal's triangle gives the number of paths ending in each slot.
    let counts = [1n];
    for (let i = 0; i < rows; i++) {
      counts = [...counts, 0n].map((x, k) => x + (counts[k - 1] ?? 0n));
    }
    assert.equal(payouts.length, counts.length);
    const paths = 2n ** BigInt(rows);
    let bonus = 0n, ordinary = 0n;
    const paid = [];
    payouts.forEach((v, k) => {
      if (v === null) bonus += counts[k];
      else {
        const tenths = units(v, 1);
        paid.push([tenths, counts[k]]);
        ordinary += BigInt(tenths) * counts[k];
      }
    });
    const choices = paths * BigInt(total);
    const unlimitedN = ordinary * BigInt(total);
    const unlimitedD = 10n * (choices - bonus * wheelSum);
    equalRatio(result.uncapped_return_exact, unlimitedN, unlimitedD);
    if (mode !== 'rain') {
      assert.equal(bonus, 0n);
      equalRatio(result.comparison_return_exact, ordinary, paths * 10n);
      continue;
    }
    // Pad every terminal path to 14 draws. The smallest award is 2, so
    // all paths have ended by then (2^14 > 10,000). Values are tenths.
    const scale = choices ** 14n;
    const memo = new Map();
    function value(a) {
      if (a >= 10000) return 100000n * scale;
      if (memo.has(a)) return memo.get(a);
      let cash = 0n, further = 0n;
      for (const [t, count] of paid) cash += BigInt(Math.min(100000, a * t)) * count;
      for (const [w, weight] of wheel) further += BigInt(weight) * value(a * w);
      const sum = cash * BigInt(total) * scale + bonus * further;
      assert.equal(sum % choices, 0n);
      memo.set(a, sum / choices);
      return sum / choices;
    }
    const n = value(1), d = 10n * scale;
    equalRatio(result.comparison_return_exact, n, d);
    assert.equal(BigInt(units(result.comparison_rtp_percent, 6)), (n * 100000000n + d - 1n) / d);
    assert.equal(BigInt(units(result.minimum_expected_loss_per_1000, 2)), (d - n) * 100000n / d);
    const short = n * 100n < d * 96n;
    if (short) below.push(rows);
    if (unlimitedN * 100n < unlimitedD * 96n) unlimitedBelow.push(rows);
    const extra = short ? BigInt(units(result.minimum_extra_loss_per_1000, 2)) : null;
    assert.equal(extra, short ? (96n * d - 100n * n) * 1000n / d : null);
    if (!short) assert.equal(result.minimum_extra_loss_per_1000, null);
  }
  assert.deepEqual(below, [8,9,11,12,13,14,15,16]);
  assert.deepEqual(unlimitedBelow, [8,9,11,12,13,15,16]);
  console.log('36 exact paytable checks passed. Rain below 96% on 8 boards at the maximum and 7 without it.');
}

function checkReplay() {
  const {server_seed: seed, client_seed: client, commitment, checkpoints, missing_nonces} =
    json('sessions/plinko.json');
  assert.equal(createHash('sha256').update(seed).digest('hex'), commitment);
  assert.deepEqual(missing_nonces, [[1, 23]]);
  assert.deepEqual(checkpoints.map(p => [p.after_rounds,p.next_nonce]),
    [[0,0],[1,24],[788,811],[2227,2250]]);
  const events = lines('raw/events.ndjson');
  const normalized = lines('normalized/rounds.ndjson');
  assert.equal(events.length, 2227);
  assert.equal(normalized.length, events.length);
  const hmac = msg => createHmac('sha256', seed).update(msg).digest();
  const summary = json('analysis/replay.json');
  let rain = 0, spins = 0, rejected = 0, cents = 0, rainCents = 0;
  for (const [i, event] of events.entries()) {
    const {risk, rows, stages} = event;
    const nonce = i === 0 ? 0 : i + 23;
    const table = boards.find(b => b.risk.toLowerCase() === risk && b.rows === rows);
    const isRain = risk === 'rain';
    const prefix = client + ':' + nonce;
    let running = 10, skipped = 0;
    assert.equal(event.stake, '0.1');
    assert.ok(stages.length > 0 && stages.length <= 51);
    for (const [index, stage] of stages.entries()) {
      const message = isRain ? prefix + ':' + index : prefix;
      const binary = hmac(message + ':plinko:0').readUInt32BE().toString(2).padStart(32,'0');
      assert.equal(stage.path.length, rows);
      assert.equal(stage.path.join(''), binary.slice(0, rows));
      const bucket = binary.slice(0, rows).split('1').length - 1;
      assert.equal(stage.bucket, bucket);
      const factor = table.payouts[bucket];
      assert.equal(stage.bucket_multiplier, String(factor ?? -1));
      assert.equal(factor === null, index < stages.length - 1);
      if (factor === null) {
        assert.ok(isRain);
        let word, j = 0;
        do {
          const digest = hmac(message + ':rain:plinko:' + Math.floor(j / 8));
          word = digest.readUInt32BE(4 * (j % 8));
          j++;
        } while (word >= 2 ** 32 - (2 ** 32 % total));
        skipped += j - 1;
        const ticket = word % total;
        let high = 0;
        const [award] = wheel.find(([,w]) => (high += w) > ticket);
        assert.equal(stage.wheel_multiplier, String(award));
        running *= award;
        spins++;
      } else {
        if (isRain) assert.equal(stage.wheel_multiplier, null);
        running = running * units(factor, 1) / 10;
      }
      assert.ok(Number.isSafeInteger(running));
      if (isRain) assert.equal(units(stage.accumulated_multiplier, 1), running);
    }
    assert.equal(units(event.multiplier, 1), running);
    // A ten-cent stake times a factor in tenths gives integer cents.
    assert.equal(units(event.payout, 2), running);
    const saved = normalized[i];
    assert.equal(saved.inferred_nonce, nonce);
    assert.equal(saved.wheel_words_rejected, skipped);
    assert.equal(saved.payout, event.payout);
    cents += running;
    rejected += skipped;
    if (isRain) { rain++; rainCents += running; }
  }
  assert.deepEqual([rain, spins, rejected], [900, 54, 2]);
  assert.equal(units(summary.payout_total, 2), cents);
  assert.equal(units(summary.rain.payout_total, 2), rainCents);
  console.log('2,227 rounds and reported payouts verified, including 900 Rain rounds and 54 wheel draws.');
}

checkMath();
checkReplay();
