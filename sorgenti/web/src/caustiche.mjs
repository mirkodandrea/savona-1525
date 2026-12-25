// Approssimazione locale della convergenza dei raggi rifratti.
// Le tre componenti sono xx, xz, zz della curvatura della superficie.
export const caustiche = `
float svCaustica(vec2 p,float t){
  vec2 deriva=sin(vec2(dot(p,vec2(1.7,.8)),dot(p,vec2(-.73,2.1)))+vec2(.52,-.37)*t);
  p+=.21*deriva+.067*sin(p.yx*6.2+vec2(.88,-.65)*t+deriva);
  vec3 a=cos(vec3(dot(p,vec2(5.4,1.7)),dot(p,vec2(-2.2,7.3)),dot(p,vec2(4.1,-4.8)))+vec3(1.33,-1.62,.94)*t);
  vec3 b=cos(vec3(dot(p,vec2(9.8,5.6)),dot(p,vec2(-5.3,11.1)),dot(p,vec2(13.7,-2.8)))+vec3(-2.14,1.86,2.37)*t);
  vec3 k=vec3(.55,.17,.054)*a.x+vec3(.047,-.156,.52)*a.y+vec3(.18,-.21,.246)*a.z
        +vec3(.22,.126,.072)*b.x+vec3(.041,-.086,.18)*b.y+vec3(.16,-.033,.007)*b.z;
  k*=1.24+.19*deriva.x;
  float det=(1.-k.x)*(1.-k.z)-k.y*k.y;
  float fuoco=.065+.049*(1.+deriva.y);
  float picco=fuoco*fuoco/(det*det+fuoco*fuoco);
  return (.78+.30*deriva.x+.13*b.z)*picco+.12*smoothstep(.0,1.2,k.x+k.z);
}`
