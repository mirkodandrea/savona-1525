// Dove comincia una partita nuova: nel vicolo davanti alla cattedrale, gia' appoggiato al muro col diario (la scena e' «furto», in richiamo.js)
import * as THREE from 'three';
const V=(x,y,z)=>new THREE.Vector3(x,y,z);
export const INIZIO={p:[-14.75,24.75,-52],yaw:.27,pit:.07};
// quello che si deve avere gia' prima di partire: il vicolo e la facciata, che la camera segue fino alla croce
export const PUNTI=[V(-14.75,25.5,-52),V(-14.4,27,-32),V(-14.5,40,-16)];
// la corda da panni tesa da casa a casa sopra la strada, alle spalle di chi legge: il trespolo della gazza. In fila: gazza, ragazzo, duomo (posto inventato, grado I)
export const FILO={t:'corda',gazza:true,a:[-10.25,31.2,-65],b:[-20.12,31.2,-65],lasco:.010,r:.011}, SUL_FILO=[-15.3,31,-65];
