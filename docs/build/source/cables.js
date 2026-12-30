// The two cables, shared by the pictures (fig.html) and the video (anim.html). Drawn by hand after photos of the
// real deck: the CAD model has no cables. Points are [x, y, z] in model coordinates, white plug first, Pi pin last.
// `zt` is the height of the table below a stack that lies face down, `h` how far a Dupont plug is above its pin.
const kbC=[[9,0x1b1b1b],[1,0xd92b3a],[3,0xf5c518],[5,0xffffff]];
const dC=[[18,0x6a45b0],[11,0xf36c21],[22,0xffffff],[24,0x1f55b5],[23,0x0f8a67],[19,0xf5c518],[6,0x1b1b1b],[17,0xd92b3a]];
const pin=n=>[30.63-2.54*Math.floor((n-1)/2),n%2?26.18:28.72];
// where each wire leaves the gap between the Pi's header and the battery holder. The first to leave lies on top
const kbOut={1:0,3:1,5:2,9:3},dOut={18:0,17:1,6:2,19:3,11:4,22:5,23:6,24:7};
const GAP=30.95,KBP=[7.8,8.8,3.1],DP=[5.5,12.6,2.4]; // plugs: length, width, height
const kbY=i=>39.2+(i-1.5)*1.9,under=(p,z)=>p.map(([x,y,a])=>[x,y,Math.min(a,z)]);

const KB={
 // from the left wall opening, around the left end of the holder, through the gap, to the pins
 tail(i){const [n]=kbC[i],[px,py]=pin(n),r=kbOut[n],y=kbY(i),z=-19.3+r*1.25,xe=-3+r*1.5,d=i-1.5;
  return [[-43.4,y-.5,-7],[-41.6,38+d*.8,-12],[-40.8,35,z],[-40,32.3,z],[-37,GAP,z],[-20,GAP,z],[xe-5,GAP,z],[xe-1,GAP,z-1.4],[xe+1.5,31.2,-22.5+r*.4],[xe+7,32,-26-r*.5],[px-7,32,-31-r*.7],[px-2,29.6,-34-r*.5],[px-.2,26.9,-32.2],[px,py,-29.4],[px,py,-26.4]]},
 free:(i,z)=>[[-72,kbY(i),z],[-70,kbY(i),z],[-66,kbY(i),z],[-55,kbY(i)-.2,z],[-47.5,kbY(i)-.4,(z-7)/2]],
 turned:i=>[[-59,kbY(i),24],[-59.1,kbY(i),22],[-59.3,kbY(i),18],[-58,kbY(i),5],[-51,kbY(i),-6]],
 // behind the keyboard's connector. The first two points are level, so that the plug sits straight. x: back of the plug, -44.4 = pushed in. k: how far the keyboard is above the plate
 plugged(i,x=-44.4,k=0){const y=kbY(i),c=k/30,a=[[x,y,33],[x-2,y,33],[x-6,y,32],[x-10,y,22],[-55,y,0]],b=[[x,y,3],[x-.7,y,3],[x-1.5,y,2.2],[x-1.3,y,-.5],[x-.2,y,-4]];return b.map((p,j)=>p.map((v,q)=>v+(a[j][q]-v)*c))},
 // on the pins, before it is led around the holder
 loose(i,zt,h=0){const [n]=kbC[i],[px,py]=pin(n),y=52+(i-1.5)*1.9,r=kbOut[n];
  return [[-66,y,zt],[-60,y,zt],[-46,y+1,zt],[-26,y+1,zt-1],[-8,46+i,-20],[px-14,38,-29-r*.8-h*.5],[px-3,30.5,-34-r*.6-h],[px-.2,27,-32.4-h],[px,py,-29.4-h],[px,py,-26.4-h]]},
 apart(i,zt){const y=52+(i-1.5)*1.9,x=-20+[3,0,1,2][i]*3.6;return [[-66,y,zt],[-60,y,zt],[-50,y+2,zt],[-38+i,62+i,zt],[x-6,64,zt-1],[x-.5,58,zt-1.5],[x,53,zt-1.5],[x,49,zt-1.5]]}};

const DC={
 tail(i){const [n]=dC[i],d=i-3.5,[px,py]=pin(n),r=dOut[n],z=-20+r*1.22,xe=16.5-r*1.3,back=px>xe+1;
  return [[37.7+d*.95,60,-7],[38.8+d*.6,58,-11],[40.6,53.5,z],[41,46,z],[41,37,z],[40.2,33,z],[37.4,GAP,z],[28,GAP,z],[xe+5,GAP,z],[xe+1,GAP,z-1.6],[xe-.6,31.1,-23],
   ...(back?[[xe+.6,31.4,-29],[(xe+px)/2,30.8,-33.4]]:[[xe-1.4,31.2,-28],[px+1.6,30.4,-32.4]]),[px,(py*2+GAP)/3,-32.2],[px,py,-29.4],[px,py,-26.4]]},
 flat:(i,zt=4.2)=>{const d=i-3.5,lx=38.2+d*.95;return under([[56+d*1.5,104,4.2],[55.4+d*1.5,100,4.2],[48+d*1.3,84,4.2],[lx+2,68.5,4.2],[lx+.2,63.4,3.4],[lx,61,0]],zt)},
 up:i=>{const d=i-3.5,lx=38.2+d*.95;return [[53+d*1.5,86,28.5],[52+d*1.5,84,25],[45+d*1.1,72,14],[lx+.8,62.2,5],[lx,60.8,0]]},
 loose(i,zt,h=0){const [n]=dC[i],d=i-3.5,[px,py]=pin(n),r=dOut[n];
  return [[62+d*1.5,102,zt],[61.6+d*1.5,98,zt],[60+d*1.5,82,zt],[57+d*1.4,66,zt],[50+d*.9,50,-14],[px+10,38+d*.4,-28-r*.5-h*.5],[px+3,31.5,-33.4-r*.3-h],[px+.2,py+.8,-32-h],[px,py,-29.4-h],[px,py,-26.4-h]]},
 apart(i,zt){const d=i-3.5,x=27-d*3.6;return [[62+d*1.5,102,zt],[61.6+d*1.5,98,zt],[60+d*1.5,84,zt],[52+d*1.2,72-d,zt],[x+4,64-d*.3,zt-1],[x+.4,58,zt-1.5],[x,53,zt-1.5],[x,49,zt-1.5]]},
 // on the table, to the back of a display that lies face up
 bench(i,zt){const d=i-3.5;return [[-12,79+d*1.5,zt],[-8,79+d*1.5,zt],[30,80+d*1.5,zt],[66,81+d*1.3,zt],[74-d*.6,72+d*.6,zt],[62-d*.5,62+d*.5,zt-2],...DC.tail(i).slice(2)]},
 // in the screen half: from the socket, around the loop of spare cable
 loop(i){const d=i-3.5,y=17+d*1.5,R=11-d*1.5,yR=28+R;return [[25.3,y,7.4],[20,y,7.4],[12,y,5.8],[12-R*.72,28-R*.7,5.6],[12-R,28,5.6],[12-R*.72,28+R*.7,5.6],[12,yR,5.6],[27,yR,5.6]]},
 slot(i){const yR=39-(i-3.5)*1.5;return [[34,yR-.3,5.4],[38.6,yR-.6,2],[39.6,yR-1,-8],[39.8,37+(yR-37)*.85,-26],[41,38+(yR-38)*.8,-42]]},
 // closed and open deck: the part that moves with the screen, then the part that stays
 shut(i){const d=i-3.5,lx=38.2+d*.95,yR=39-d*1.5;return [[[lx-3,yR+.8,5.6],[lx,yR+5,5.5]],[[lx,60.2,4.5],[lx,60.6,0]]]},
 open(i){const d=i-3.5,lx=38.2+d*.95,yR=39-d*1.5;return [[[37-d*.8,yR-1,5.6],[38.4-d*.95,yR-6,5.6]],[[38.2-d*.5,75,5.6],[lx,66,5.4],[lx,60.2,4.5],[lx,60.6,0]]]}};

// place of a white plug, from the ends of its wires: [[end, next point], ...] as THREE vectors
const plugMatrix=(E,length,m)=>{const c=new THREE.Vector3,d=new THREE.Vector3;for(const [a,b] of E){c.add(a);d.add(a).sub(b)}c.multiplyScalar(1/E.length);d.normalize();
 const Z=d.clone().cross(E[E.length-1][0].clone().sub(E[0][0])).normalize(),Y=Z.clone().cross(d);return m.makeBasis(d,Y,Z).setPosition(c.addScaledVector(d,length/2))};
