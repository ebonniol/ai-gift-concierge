// Execute with Node 26 from the pinned development environment.
import {suggest,limits,openings} from "./notes.ts";
import assert from "node:assert/strict";
const fixtures=[];
for(const event of ["Birthday","Anniversary","Christmas","Graduation","New home"])
 for(const tone of Object.keys(openings))
  for(const length of Object.keys(limits))
   for(const version of [0,1])
    fixtures.push([tone,length,version,event,"mother","Enjoy your garden!"]);
for(const args of fixtures){
 const text=suggest(...args);
 assert(text.toLowerCase().includes(args[3].toLowerCase()));
 assert(text.includes(openings[args[0]][args[2]]));
 assert(text.length<=limits[args[1]]);
 assert(!/remember when|last year|always loved|we used to/i.test(text));
}
const times=[];
for(let i=0;i<101;i++){
 const start=performance.now();
 for(const args of fixtures)suggest(...args);
 if(i)times.push(performance.now()-start);
}
times.sort((a,b)=>a-b);
console.log("Valid notes",fixtures.length,"batch median and p95 ms",times[49],times[94]);
