// Local ES module bridge exposing Three.js r160 GLTF/Draco/SkeletonUtils to index.html & open-world engine.
import * as THREE_MOD from 'three';
import { GLTFLoader } from '../vendor/three/loaders/GLTFLoader.js';
import { DRACOLoader } from '../vendor/three/loaders/DRACOLoader.js';
import * as SkeletonUtils from '../vendor/three/utils/SkeletonUtils.js';

window.THREE_EXT = {
  THREE_MOD,
  GLTFLoader,
  DRACOLoader,
  SkeletonUtils,
  ready: true,
};
window.dispatchEvent(new CustomEvent('three-ext-ready', { detail: window.THREE_EXT }));
