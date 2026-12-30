// Execute the actual inline calculator with a minimal DOM and verify the decision outputs.
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const vm = require('node:vm');
const root = process.argv[2] || '.';
const html = readFileSync(root+'/tools/roi-calculator/index.html','utf8');
const script = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m=>m[1]).find(s=>s.includes('function calculateROI()'));
assert.ok(script, 'Calculator script is present');
const elements = {};
function element(id) {
  return elements[id] ||= {value:'', textContent:'', style:{}, events:{}, children:[], classList:{toggle(){}}, addEventListener(name,cb){this.events[name] ||= [];this.events[name].push(cb);}, appendChild(child){this.children.push(child);},set innerHTML(s){this.children=[];this.html=s;},get innerHTML(){return this.html;},scrollIntoView(){}};
}
for (const [id,v,min,max] of [['investment',12000,1000,100000],['adr',160,50,1000],['occupancy',60,1,100],['bookings',12,1,31],['assumedUplift',0,0,100]]) {
  Object.assign(element(id),{value:String(v),min:String(min),max:String(max)});
}
const sandbox={document:{getElementById:element,createElement:()=>({})},window:{innerWidth:1200},setTimeout:fn=>fn()};
vm.createContext(sandbox); vm.runInContext(script,sandbox);
const run=()=>vm.runInContext('calculateROI()',sandbox);
function change(id,v){element(id).value=String(v);for(const cb of element(id).events.input||[])cb();}
run();
assert.equal(element('roiBar').style.width,'0%');
assert.match(element('roiBarLabel').textContent,/^0% of design cost covered/);
assert.equal(element('metricROI').textContent,'-100%');
assert.equal(element('metricPayback').textContent,'None');
change('assumedUplift',10);
assert.equal(element('results').style.display,'none');
run();
assert.match(element('roiBarLabel').textContent,/57\.6% of design cost covered/);
assert.equal(element('metricPayback').textContent,'42');
assert.match(element('paybackMarker').textContent,/outside this 24-month/);
assert.equal(element('metric24Month').textContent,'$6,912');
change('assumedUplift',50);run();
assert.equal(element('roiBar').style.width,'100%');
assert.match(element('roiBarLabel').textContent,/288% of design cost covered/);
assert.equal(element('metricPayback').textContent,'9');
change('investment',100001);run();
assert.equal(element('results').style.display,'none');
assert.match(element('scenario-status').textContent,/within the displayed ranges/);
change('investment',12000);change('assumedUplift','');run();
assert.equal(element('results').style.display,'none');
change('assumedUplift',0);run();
assert.equal(element('roiBar').style.width,'0%');
assert.equal(element('metricPayback').textContent,'None');
console.log('Design scenario: zero, partial/full coverage, delayed payback, invalid input, and stale result prevention passed.');
