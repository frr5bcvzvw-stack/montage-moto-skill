import React, {useMemo} from 'react';
import * as THREE from 'three';
import gsap from 'gsap';
import {ThreeCanvas} from '@remotion/three';
import {AbsoluteFill, random, useCurrentFrame, useVideoConfig} from 'remotion';

const W = 1440, H = 810, D = 1100, N = 760;
const HELMET = [0, 135, 0]; // world units are pixels on the rider's plane

// Paused GSAP timeline, seeked to the current frame: never plays on the clock.
const useTimeline = () => {
  const frame = useCurrentFrame(), {fps} = useVideoConfig();
  const {tl, s} = useMemo(() => {
    const s = {halo: 0, rays: 0, ring: 0, ringA: 0, heat: 1, push: 0};
    const tl = gsap.timeline({paused: true});
    tl.fromTo(s, {halo: 1.15}, {halo: 0, duration: 3.2, ease: 'power2.out'}, 0)
      .fromTo(s, {rays: 1}, {rays: 0, duration: 1.5, ease: 'power2.out'}, 0)
      .fromTo(s, {ring: 120}, {ring: 1050, duration: 0.6, ease: 'expo.out'}, 0)
      .fromTo(s, {ringA: 1}, {ringA: 0, duration: 0.5, ease: 'power1.in'}, 0)
      .fromTo(s, {push: 0}, {push: 90, duration: 3.4, ease: 'sine.out'}, 0)
      .to(s, {heat: 1.7, duration: 0.03, ease: 'power3.out'}, 2.09) // kick
      .to(s, {heat: 1, duration: 0.3, ease: 'power2.in'}, 2.12);
    return {tl, s};
  }, []);
  tl.seek(frame / fps, true);
  return {...s, t: frame / fps};
};

const sparkGeometry = () => {
  const g = new THREE.InstancedBufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3));
  g.setIndex([0, 1, 2, 0, 2, 3]);
  const dir = [], a = [], b = [];
  for (let i = 0; i < N; i++) {
    const r = (k) => random(`spark-${i}-${k}`);
    const th = r('th') * Math.PI * 2, z = r('front') < 0.24 ? 0.1 + 0.75 * r('z') : -0.8 * r('z');
    const q = Math.sqrt(1 - z * z);
    dir.push(Math.cos(th) * q, Math.sin(th) * q * 0.85, z);
    const gauss = Math.sqrt(-2 * Math.log(1 - r('g1') * 0.9999)) * Math.cos(6.283 * r('g2'));
    a.push(r('b') < 0.7 ? r('born') * 0.06 : 0.06 + r('born') ** 1.5 * 0.9, 1250 * Math.exp(0.5 * gauss), 2.2 + 2 * r('drag'), 1.0 + 2.2 * r('life'));
    b.push(2.6 + 3.8 * r("size") ** 2, r('heat'), 6.283 * r('ph'), 3 + 6 * r('fq'));
  }
  const add = (n, v, k) => g.setAttribute(n, new THREE.InstancedBufferAttribute(new Float32Array(v), k));
  add('aDir', dir, 3); add('aA', a, 4); add('aB', b, 4);
  g.instanceCount = N;
  return g;
};

const sparkVert = /* glsl */ `
uniform float uT, uFront; attribute vec3 aDir; attribute vec4 aA, aB;
varying vec2 vP; varying float vLum, vHeat, vAsp;
vec3 at(float s){
  float d=(1.-exp(-aA.z*s))/aA.z;
  vec3 p=aDir*(vec3(125.,120.,110.)+aA.y*d);
  p.y+=30.*s-62.*s*s; p.x+=50.*s*sin(aB.w*.5*s+aB.z); p.y+=16.*sin(aB.w*.6*s+aB.z);
  return p;
}
void main(){
  float s=uT-aA.x, q=clamp(s/aA.w,0.,1.);
  bool on = s>0. && q<1. && (aDir.z>0. ? 1. : 0.)==uFront;
  vec4 c1=projectionMatrix*modelViewMatrix*vec4(at(max(s,0.)),1.);
  vec4 c0=projectionMatrix*modelViewMatrix*vec4(at(max(s-.013,0.)),1.);
  vec2 px=vec2(720.,405.); vec2 a=c0.xy/c0.w*px, b=c1.xy/c1.w*px;
  float r=clamp(aB.x*1100./c1.w,1.,9.); vec2 v=b-a; float L=length(v);
  vec2 u=L>.01?v/L:vec2(1.,0.); float hl=L*.5+r;
  vec2 pos=(a+b)*.5+u*position.x*hl+vec2(-u.y,u.x)*position.y*r;
  vP=position.xy; vAsp=hl/r; vHeat=aB.y*(1.-.6*q);
  vLum=pow(1.-q,.9)*(.72+.28*sin(aB.w*4.*s+aB.z));
  gl_Position = on ? vec4(pos/px,0.,1.) : vec4(9.,9.,9.,1.);
}`;
const sparkFrag = /* glsl */ `
uniform float uHeat; varying vec2 vP; varying float vLum, vHeat, vAsp;
void main(){
  vec2 p=vec2(max(abs(vP.x)*vAsp-(vAsp-1.),0.),vP.y); float d=length(p);
  float a=smoothstep(1.,.45,d)*mix(.35,1.,vP.x*.5+.5);
  vec3 c=mix(vec3(1.,.30,.05),vec3(1.,.80,.42),vHeat*vHeat);
  gl_FragColor=vec4(c*a*vLum*uHeat,1.);
}`;
const lightFrag = /* glsl */ `
uniform float uHalo,uRays,uRing,uRingA,uT; varying vec2 vP;
float h(float n){return fract(sin(n*127.1)*43758.5);}
float n1(float x){float i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(h(mod(i,64.)),h(mod(i+1.,64.)),f);}
void main(){
  vec2 p=vP/vec2(1.2,1.); float r=length(p), an=(atan(p.y,p.x)/6.28318+.5)*64.;
  float halo=(exp(-r*r/48000.)*.7+exp(-r/300.)*.45)*uHalo;
  float ray=pow(n1(an+uT*1.5)*n1(an*2.+9.-uT),1.6)*exp(-r/420.)*uRays*1.1;
  float x=(r-uRing)/(18.+uRing*.05); float ring=exp(-x*x)*uRingA*.55;
  gl_FragColor=vec4(vec3(1.,.76,.50)*(halo+ray+ring)*.8,1.);
}`;
const lightVert = `varying vec2 vP; void main(){vP=position.xy; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`;
const mat = {transparent: true, depthTest: false, depthWrite: false, blending: THREE.AdditiveBlending};

const Pass = ({kind, s}) => {
  const geo = useMemo(sparkGeometry, []);
  // Own the material: R3F copies a `uniforms` prop once, which froze time on the first frame of each tab.
  const material = useMemo(() => new THREE.ShaderMaterial({
    ...mat, vertexShader: kind === 'light' ? lightVert : sparkVert, fragmentShader: kind === 'light' ? lightFrag : sparkFrag,
    uniforms: Object.fromEntries(['uT', 'uFront', 'uHeat', 'uHalo', 'uRays', 'uRing', 'uRingA'].map((k) => [k, {value: 0}])),
  }), [kind]);
  const uni = material.uniforms;
  uni.uT.value = s.t; uni.uFront.value = kind === 'front' ? 1 : 0; uni.uHeat.value = s.heat;
  uni.uHalo.value = s.halo; uni.uRays.value = s.rays; uni.uRing.value = s.ring; uni.uRingA.value = s.ringA;
  return (
    <ThreeCanvas width={W} height={H} style={{background: '#000'}} gl={{antialias: false}} flat linear
      camera={{fov: (2 * Math.atan(H / 2 / D) * 180) / Math.PI, near: 10, far: 6000, position: [0, 0, D]}}>
      <group position={[HELMET[0], HELMET[1], s.push]}>
        {kind === 'light' ? (
          <mesh frustumCulled={false}><planeGeometry args={[4000, 3000]} />
            <primitive object={material} attach="material" /></mesh>
        ) : (
          <mesh geometry={geo} frustumCulled={false}>
            <primitive object={material} attach="material" /></mesh>
        )}
      </group>
    </ThreeCanvas>
  );
};

export const DropFx = () => {
  const s = useTimeline();
  return <AbsoluteFill style={{background: '#000'}}>{['back', 'front', 'light'].map((k) => <Pass key={k} kind={k} s={s} />)}</AbsoluteFill>;
};
