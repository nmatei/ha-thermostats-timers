const t=globalThis,e=t.ShadowRoot&&(void 0===t.ShadyCSS||t.ShadyCSS.nativeShadow)&&"adoptedStyleSheets"in Document.prototype&&"replace"in CSSStyleSheet.prototype,i=Symbol(),r=new WeakMap;let s=class{constructor(t,e,r){if(this._$cssResult$=!0,r!==i)throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");this.cssText=t,this.t=e}get styleSheet(){let t=this.o;const i=this.t;if(e&&void 0===t){const e=void 0!==i&&1===i.length;e&&(t=r.get(i)),void 0===t&&((this.o=t=new CSSStyleSheet).replaceSync(this.cssText),e&&r.set(i,t))}return t}toString(){return this.cssText}};const o=e?t=>t:t=>t instanceof CSSStyleSheet?(t=>{let e="";for(const i of t.cssRules)e+=i.cssText;return(t=>new s("string"==typeof t?t:t+"",void 0,i))(e)})(t):t,{is:n,defineProperty:a,getOwnPropertyDescriptor:l,getOwnPropertyNames:c,getOwnPropertySymbols:h,getPrototypeOf:d}=Object,u=globalThis,p=u.trustedTypes,m=p?p.emptyScript:"",_=u.reactiveElementPolyfillSupport,f=(t,e)=>t,v={toAttribute(t,e){switch(e){case Boolean:t=t?m:null;break;case Object:case Array:t=null==t?t:JSON.stringify(t)}return t},fromAttribute(t,e){let i=t;switch(e){case Boolean:i=null!==t;break;case Number:i=null===t?null:Number(t);break;case Object:case Array:try{i=JSON.parse(t)}catch(t){i=null}}return i}},g=(t,e)=>!n(t,e),$={attribute:!0,type:String,converter:v,reflect:!1,useDefault:!1,hasChanged:g};Symbol.metadata??=Symbol("metadata"),u.litPropertyMetadata??=new WeakMap;let b=class extends HTMLElement{static addInitializer(t){this._$Ei(),(this.l??=[]).push(t)}static get observedAttributes(){return this.finalize(),this._$Eh&&[...this._$Eh.keys()]}static createProperty(t,e=$){if(e.state&&(e.attribute=!1),this._$Ei(),this.prototype.hasOwnProperty(t)&&((e=Object.create(e)).wrapped=!0),this.elementProperties.set(t,e),!e.noAccessor){const i=Symbol(),r=this.getPropertyDescriptor(t,i,e);void 0!==r&&a(this.prototype,t,r)}}static getPropertyDescriptor(t,e,i){const{get:r,set:s}=l(this.prototype,t)??{get(){return this[e]},set(t){this[e]=t}};return{get:r,set(e){const o=r?.call(this);s?.call(this,e),this.requestUpdate(t,o,i)},configurable:!0,enumerable:!0}}static getPropertyOptions(t){return this.elementProperties.get(t)??$}static _$Ei(){if(this.hasOwnProperty(f("elementProperties")))return;const t=d(this);t.finalize(),void 0!==t.l&&(this.l=[...t.l]),this.elementProperties=new Map(t.elementProperties)}static finalize(){if(this.hasOwnProperty(f("finalized")))return;if(this.finalized=!0,this._$Ei(),this.hasOwnProperty(f("properties"))){const t=this.properties,e=[...c(t),...h(t)];for(const i of e)this.createProperty(i,t[i])}const t=this[Symbol.metadata];if(null!==t){const e=litPropertyMetadata.get(t);if(void 0!==e)for(const[t,i]of e)this.elementProperties.set(t,i)}this._$Eh=new Map;for(const[t,e]of this.elementProperties){const i=this._$Eu(t,e);void 0!==i&&this._$Eh.set(i,t)}this.elementStyles=this.finalizeStyles(this.styles)}static finalizeStyles(t){const e=[];if(Array.isArray(t)){const i=new Set(t.flat(1/0).reverse());for(const t of i)e.unshift(o(t))}else void 0!==t&&e.push(o(t));return e}static _$Eu(t,e){const i=e.attribute;return!1===i?void 0:"string"==typeof i?i:"string"==typeof t?t.toLowerCase():void 0}constructor(){super(),this._$Ep=void 0,this.isUpdatePending=!1,this.hasUpdated=!1,this._$Em=null,this._$Ev()}_$Ev(){this._$ES=new Promise(t=>this.enableUpdating=t),this._$AL=new Map,this._$E_(),this.requestUpdate(),this.constructor.l?.forEach(t=>t(this))}addController(t){(this._$EO??=new Set).add(t),void 0!==this.renderRoot&&this.isConnected&&t.hostConnected?.()}removeController(t){this._$EO?.delete(t)}_$E_(){const t=new Map,e=this.constructor.elementProperties;for(const i of e.keys())this.hasOwnProperty(i)&&(t.set(i,this[i]),delete this[i]);t.size>0&&(this._$Ep=t)}createRenderRoot(){const i=this.shadowRoot??this.attachShadow(this.constructor.shadowRootOptions);return((i,r)=>{if(e)i.adoptedStyleSheets=r.map(t=>t instanceof CSSStyleSheet?t:t.styleSheet);else for(const e of r){const r=document.createElement("style"),s=t.litNonce;void 0!==s&&r.setAttribute("nonce",s),r.textContent=e.cssText,i.appendChild(r)}})(i,this.constructor.elementStyles),i}connectedCallback(){this.renderRoot??=this.createRenderRoot(),this.enableUpdating(!0),this._$EO?.forEach(t=>t.hostConnected?.())}enableUpdating(t){}disconnectedCallback(){this._$EO?.forEach(t=>t.hostDisconnected?.())}attributeChangedCallback(t,e,i){this._$AK(t,i)}_$ET(t,e){const i=this.constructor.elementProperties.get(t),r=this.constructor._$Eu(t,i);if(void 0!==r&&!0===i.reflect){const s=(void 0!==i.converter?.toAttribute?i.converter:v).toAttribute(e,i.type);this._$Em=t,null==s?this.removeAttribute(r):this.setAttribute(r,s),this._$Em=null}}_$AK(t,e){const i=this.constructor,r=i._$Eh.get(t);if(void 0!==r&&this._$Em!==r){const t=i.getPropertyOptions(r),s="function"==typeof t.converter?{fromAttribute:t.converter}:void 0!==t.converter?.fromAttribute?t.converter:v;this._$Em=r;const o=s.fromAttribute(e,t.type);this[r]=o??this._$Ej?.get(r)??o,this._$Em=null}}requestUpdate(t,e,i,r=!1,s){if(void 0!==t){const o=this.constructor;if(!1===r&&(s=this[t]),i??=o.getPropertyOptions(t),!((i.hasChanged??g)(s,e)||i.useDefault&&i.reflect&&s===this._$Ej?.get(t)&&!this.hasAttribute(o._$Eu(t,i))))return;this.C(t,e,i)}!1===this.isUpdatePending&&(this._$ES=this._$EP())}C(t,e,{useDefault:i,reflect:r,wrapped:s},o){i&&!(this._$Ej??=new Map).has(t)&&(this._$Ej.set(t,o??e??this[t]),!0!==s||void 0!==o)||(this._$AL.has(t)||(this.hasUpdated||i||(e=void 0),this._$AL.set(t,e)),!0===r&&this._$Em!==t&&(this._$Eq??=new Set).add(t))}async _$EP(){this.isUpdatePending=!0;try{await this._$ES}catch(t){Promise.reject(t)}const t=this.scheduleUpdate();return null!=t&&await t,!this.isUpdatePending}scheduleUpdate(){return this.performUpdate()}performUpdate(){if(!this.isUpdatePending)return;if(!this.hasUpdated){if(this.renderRoot??=this.createRenderRoot(),this._$Ep){for(const[t,e]of this._$Ep)this[t]=e;this._$Ep=void 0}const t=this.constructor.elementProperties;if(t.size>0)for(const[e,i]of t){const{wrapped:t}=i,r=this[e];!0!==t||this._$AL.has(e)||void 0===r||this.C(e,void 0,i,r)}}let t=!1;const e=this._$AL;try{t=this.shouldUpdate(e),t?(this.willUpdate(e),this._$EO?.forEach(t=>t.hostUpdate?.()),this.update(e)):this._$EM()}catch(e){throw t=!1,this._$EM(),e}t&&this._$AE(e)}willUpdate(t){}_$AE(t){this._$EO?.forEach(t=>t.hostUpdated?.()),this.hasUpdated||(this.hasUpdated=!0,this.firstUpdated(t)),this.updated(t)}_$EM(){this._$AL=new Map,this.isUpdatePending=!1}get updateComplete(){return this.getUpdateComplete()}getUpdateComplete(){return this._$ES}shouldUpdate(t){return!0}update(t){this._$Eq&&=this._$Eq.forEach(t=>this._$ET(t,this[t])),this._$EM()}updated(t){}firstUpdated(t){}};b.elementStyles=[],b.shadowRootOptions={mode:"open"},b[f("elementProperties")]=new Map,b[f("finalized")]=new Map,_?.({ReactiveElement:b}),(u.reactiveElementVersions??=[]).push("2.1.2");const y=globalThis,x=t=>t,w=y.trustedTypes,A=w?w.createPolicy("lit-html",{createHTML:t=>t}):void 0,S="$lit$",E=`lit$${Math.random().toFixed(9).slice(2)}$`,k="?"+E,C=`<${k}>`,T=document,P=()=>T.createComment(""),M=t=>null===t||"object"!=typeof t&&"function"!=typeof t,N=Array.isArray,O="[ \t\n\f\r]",U=/<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g,z=/-->/g,H=/>/g,R=RegExp(`>|${O}(?:([^\\s"'>=/]+)(${O}*=${O}*(?:[^ \t\n\f\r"'\`<>=]|("|')|))|$)`,"g"),D=/'/g,j=/"/g,I=/^(?:script|style|textarea|title)$/i,L=(t=>(e,...i)=>({_$litType$:t,strings:e,values:i}))(1),V=Symbol.for("lit-noChange"),B=Symbol.for("lit-nothing"),q=new WeakMap,W=T.createTreeWalker(T,129);function F(t,e){if(!N(t)||!t.hasOwnProperty("raw"))throw Error("invalid template strings array");return void 0!==A?A.createHTML(e):e}const K=(t,e)=>{const i=t.length-1,r=[];let s,o=2===e?"<svg>":3===e?"<math>":"",n=U;for(let e=0;e<i;e++){const i=t[e];let a,l,c=-1,h=0;for(;h<i.length&&(n.lastIndex=h,l=n.exec(i),null!==l);)h=n.lastIndex,n===U?"!--"===l[1]?n=z:void 0!==l[1]?n=H:void 0!==l[2]?(I.test(l[2])&&(s=RegExp("</"+l[2],"g")),n=R):void 0!==l[3]&&(n=R):n===R?">"===l[0]?(n=s??U,c=-1):void 0===l[1]?c=-2:(c=n.lastIndex-l[2].length,a=l[1],n=void 0===l[3]?R:'"'===l[3]?j:D):n===j||n===D?n=R:n===z||n===H?n=U:(n=R,s=void 0);const d=n===R&&t[e+1].startsWith("/>")?" ":"";o+=n===U?i+C:c>=0?(r.push(a),i.slice(0,c)+S+i.slice(c)+E+d):i+E+(-2===c?e:d)}return[F(t,o+(t[i]||"<?>")+(2===e?"</svg>":3===e?"</math>":"")),r]};class J{constructor({strings:t,_$litType$:e},i){let r;this.parts=[];let s=0,o=0;const n=t.length-1,a=this.parts,[l,c]=K(t,e);if(this.el=J.createElement(l,i),W.currentNode=this.el.content,2===e||3===e){const t=this.el.content.firstChild;t.replaceWith(...t.childNodes)}for(;null!==(r=W.nextNode())&&a.length<n;){if(1===r.nodeType){if(r.hasAttributes())for(const t of r.getAttributeNames())if(t.endsWith(S)){const e=c[o++],i=r.getAttribute(t).split(E),n=/([.?@])?(.*)/.exec(e);a.push({type:1,index:s,name:n[2],strings:i,ctor:"."===n[1]?Y:"?"===n[1]?tt:"@"===n[1]?et:X}),r.removeAttribute(t)}else t.startsWith(E)&&(a.push({type:6,index:s}),r.removeAttribute(t));if(I.test(r.tagName)){const t=r.textContent.split(E),e=t.length-1;if(e>0){r.textContent=w?w.emptyScript:"";for(let i=0;i<e;i++)r.append(t[i],P()),W.nextNode(),a.push({type:2,index:++s});r.append(t[e],P())}}}else if(8===r.nodeType)if(r.data===k)a.push({type:2,index:s});else{let t=-1;for(;-1!==(t=r.data.indexOf(E,t+1));)a.push({type:7,index:s}),t+=E.length-1}s++}}static createElement(t,e){const i=T.createElement("template");return i.innerHTML=t,i}}function Z(t,e,i=t,r){if(e===V)return e;let s=void 0!==r?i._$Co?.[r]:i._$Cl;const o=M(e)?void 0:e._$litDirective$;return s?.constructor!==o&&(s?._$AO?.(!1),void 0===o?s=void 0:(s=new o(t),s._$AT(t,i,r)),void 0!==r?(i._$Co??=[])[r]=s:i._$Cl=s),void 0!==s&&(e=Z(t,s._$AS(t,e.values),s,r)),e}class G{constructor(t,e){this._$AV=[],this._$AN=void 0,this._$AD=t,this._$AM=e}get parentNode(){return this._$AM.parentNode}get _$AU(){return this._$AM._$AU}u(t){const{el:{content:e},parts:i}=this._$AD,r=(t?.creationScope??T).importNode(e,!0);W.currentNode=r;let s=W.nextNode(),o=0,n=0,a=i[0];for(;void 0!==a;){if(o===a.index){let e;2===a.type?e=new Q(s,s.nextSibling,this,t):1===a.type?e=new a.ctor(s,a.name,a.strings,this,t):6===a.type&&(e=new it(s,this,t)),this._$AV.push(e),a=i[++n]}o!==a?.index&&(s=W.nextNode(),o++)}return W.currentNode=T,r}p(t){let e=0;for(const i of this._$AV)void 0!==i&&(void 0!==i.strings?(i._$AI(t,i,e),e+=i.strings.length-2):i._$AI(t[e])),e++}}class Q{get _$AU(){return this._$AM?._$AU??this._$Cv}constructor(t,e,i,r){this.type=2,this._$AH=B,this._$AN=void 0,this._$AA=t,this._$AB=e,this._$AM=i,this.options=r,this._$Cv=r?.isConnected??!0}get parentNode(){let t=this._$AA.parentNode;const e=this._$AM;return void 0!==e&&11===t?.nodeType&&(t=e.parentNode),t}get startNode(){return this._$AA}get endNode(){return this._$AB}_$AI(t,e=this){t=Z(this,t,e),M(t)?t===B||null==t||""===t?(this._$AH!==B&&this._$AR(),this._$AH=B):t!==this._$AH&&t!==V&&this._(t):void 0!==t._$litType$?this.$(t):void 0!==t.nodeType?this.T(t):(t=>N(t)||"function"==typeof t?.[Symbol.iterator])(t)?this.k(t):this._(t)}O(t){return this._$AA.parentNode.insertBefore(t,this._$AB)}T(t){this._$AH!==t&&(this._$AR(),this._$AH=this.O(t))}_(t){this._$AH!==B&&M(this._$AH)?this._$AA.nextSibling.data=t:this.T(T.createTextNode(t)),this._$AH=t}$(t){const{values:e,_$litType$:i}=t,r="number"==typeof i?this._$AC(t):(void 0===i.el&&(i.el=J.createElement(F(i.h,i.h[0]),this.options)),i);if(this._$AH?._$AD===r)this._$AH.p(e);else{const t=new G(r,this),i=t.u(this.options);t.p(e),this.T(i),this._$AH=t}}_$AC(t){let e=q.get(t.strings);return void 0===e&&q.set(t.strings,e=new J(t)),e}k(t){N(this._$AH)||(this._$AH=[],this._$AR());const e=this._$AH;let i,r=0;for(const s of t)r===e.length?e.push(i=new Q(this.O(P()),this.O(P()),this,this.options)):i=e[r],i._$AI(s),r++;r<e.length&&(this._$AR(i&&i._$AB.nextSibling,r),e.length=r)}_$AR(t=this._$AA.nextSibling,e){for(this._$AP?.(!1,!0,e);t!==this._$AB;){const e=x(t).nextSibling;x(t).remove(),t=e}}setConnected(t){void 0===this._$AM&&(this._$Cv=t,this._$AP?.(t))}}class X{get tagName(){return this.element.tagName}get _$AU(){return this._$AM._$AU}constructor(t,e,i,r,s){this.type=1,this._$AH=B,this._$AN=void 0,this.element=t,this.name=e,this._$AM=r,this.options=s,i.length>2||""!==i[0]||""!==i[1]?(this._$AH=Array(i.length-1).fill(new String),this.strings=i):this._$AH=B}_$AI(t,e=this,i,r){const s=this.strings;let o=!1;if(void 0===s)t=Z(this,t,e,0),o=!M(t)||t!==this._$AH&&t!==V,o&&(this._$AH=t);else{const r=t;let n,a;for(t=s[0],n=0;n<s.length-1;n++)a=Z(this,r[i+n],e,n),a===V&&(a=this._$AH[n]),o||=!M(a)||a!==this._$AH[n],a===B?t=B:t!==B&&(t+=(a??"")+s[n+1]),this._$AH[n]=a}o&&!r&&this.j(t)}j(t){t===B?this.element.removeAttribute(this.name):this.element.setAttribute(this.name,t??"")}}class Y extends X{constructor(){super(...arguments),this.type=3}j(t){this.element[this.name]=t===B?void 0:t}}class tt extends X{constructor(){super(...arguments),this.type=4}j(t){this.element.toggleAttribute(this.name,!!t&&t!==B)}}class et extends X{constructor(t,e,i,r,s){super(t,e,i,r,s),this.type=5}_$AI(t,e=this){if((t=Z(this,t,e,0)??B)===V)return;const i=this._$AH,r=t===B&&i!==B||t.capture!==i.capture||t.once!==i.once||t.passive!==i.passive,s=t!==B&&(i===B||r);r&&this.element.removeEventListener(this.name,this,i),s&&this.element.addEventListener(this.name,this,t),this._$AH=t}handleEvent(t){"function"==typeof this._$AH?this._$AH.call(this.options?.host??this.element,t):this._$AH.handleEvent(t)}}class it{constructor(t,e,i){this.element=t,this.type=6,this._$AN=void 0,this._$AM=e,this.options=i}get _$AU(){return this._$AM._$AU}_$AI(t){Z(this,t)}}const rt=y.litHtmlPolyfillSupport;rt?.(J,Q),(y.litHtmlVersions??=[]).push("3.3.3");const st=globalThis;class ot extends b{constructor(){super(...arguments),this.renderOptions={host:this},this._$Do=void 0}createRenderRoot(){const t=super.createRenderRoot();return this.renderOptions.renderBefore??=t.firstChild,t}update(t){const e=this.render();this.hasUpdated||(this.renderOptions.isConnected=this.isConnected),super.update(t),this._$Do=((t,e,i)=>{const r=i?.renderBefore??e;let s=r._$litPart$;if(void 0===s){const t=i?.renderBefore??null;r._$litPart$=s=new Q(e.insertBefore(P(),t),t,void 0,i??{})}return s._$AI(t),s})(e,this.renderRoot,this.renderOptions)}connectedCallback(){super.connectedCallback(),this._$Do?.setConnected(!0)}disconnectedCallback(){super.disconnectedCallback(),this._$Do?.setConnected(!1)}render(){return V}}ot._$litElement$=!0,ot.finalized=!0,st.litElementHydrateSupport?.({LitElement:ot});const nt=st.litElementPolyfillSupport;nt?.({LitElement:ot}),(st.litElementVersions??=[]).push("4.2.2");const at={card_name:"Thermostats Timers",card_description:"Run each thermostat or air conditioner at its comfort temperature for a while.",default_title:"Timers",unit_h:"h",unit_min:"min",start_for:"{name}: {value} {unit}",remaining:"Time left",start:"Start a timer",stop:"Stop the timer",stop_question:"Stop the timer?",stop_yes:"Stop",stop_no:"Keep",event_until:"until {time}",change_temperature:"Change the target temperature",temperature_down:"Lower",temperature_up:"Higher",temperature_now:"Only now",temperature_now_hint:"Held while the timer runs or the current event is in progress, then back to the comfort temperature.",temperature_save:"Save as comfort temperature",comfort_now:"Comfort now: {value}",temperature_cancel:"Cancel",unavailable:"The device does not answer. It is set as soon as it does.",not_found:"{entity} is not a Thermostats Timers device.",no_devices:"No devices yet. Add them in Settings → Devices & services → Thermostats Timers → Add device.",editor_title:"Title",editor_entities:"Devices (empty: all)",editor_durations:"Durations in minutes"},lt={en:at,ro:{card_name:"Thermostats Timers",card_description:"Pornește fiecare termostat sau aer condiționat la temperatura de confort pentru un timp.",default_title:"Timere",unit_h:"h",unit_min:"min",start_for:"{name}: {value} {unit}",remaining:"Timp rămas",start:"Pornește un timer",stop:"Oprește timerul",stop_question:"Oprești timerul?",stop_yes:"Oprește",stop_no:"Păstrează",event_until:"până la {time}",change_temperature:"Schimbă temperatura țintă",temperature_down:"Mai puțin",temperature_up:"Mai mult",temperature_now:"Doar acum",temperature_now_hint:"Ținută cât timp rulează timerul sau evenimentul curent e în desfășurare, apoi revine la temperatura Comfort.",temperature_save:"Salvează ca temperatură Comfort",comfort_now:"Comfort acum: {value}",temperature_cancel:"Renunță",unavailable:"Dispozitivul nu răspunde. Este setat imediat ce răspunde.",not_found:"{entity} nu este un dispozitiv Thermostats Timers.",no_devices:"Niciun dispozitiv încă. Adaugă-le din Setări → Dispozitive și servicii → Thermostats Timers → Adaugă dispozitiv.",editor_title:"Titlu",editor_entities:"Dispozitive (gol: toate)",editor_durations:"Durate în minute"}};function ct(t){return lt[(t||"en").split("-")[0]]??at}function ht(t,e){return t.replace(/\{(\w+)\}/g,(t,i)=>String(e[i]??""))}const dt=[30,60,120,180,240];function ut(t){const e=(Array.isArray(t)?t:[]).map(t=>Math.round(Number(t))).filter(t=>Number.isFinite(t)&&t>=1&&t<=1440),i=[...new Set(e)].sort((t,e)=>t-e);return i.length?i:dt}function pt(t){return Math.min(Math.max(t,0),720)/720}function mt(t,e){if(!t)return!1;const i=Date.parse(t);return Number.isFinite(i)&&i<=e}const _t="thermostats_timers",ft="thermostats-timers-card";class vt extends ot{constructor(){super(...arguments),this._config={},this._now=Date.now(),this._confirm=null,this._open=null,this._tune=null,this._tuneValue=21,this._busy=null,this._error=""}static getConfigElement(){return document.createElement(`${ft}-editor`)}static getStubConfig(t){return{title:ct(t.locale?.language??t.language).default_title}}setConfig(t){this._config={...t},this._confirm=null,this._open=null,this._tune=null}getCardSize(){return 1+this._entities.length}disconnectedCallback(){super.disconnectedCallback(),this._stopTick()}updated(){this._entities.some(t=>{const e=this.hass?.states[t]?.attributes;return e?.timer_ends_at||e?.calendar_starts_at&&!mt(e.calendar_starts_at,this._now)})&&this.isConnected?this._tick??=window.setInterval(()=>this._now=Date.now(),1e3):this._stopTick()}_stopTick(){window.clearInterval(this._tick),this._tick=void 0}get _t(){return ct(this.hass?.locale?.language??this.hass?.language)}get _entities(){const t=this.hass;return t?this._config.entities?.length?this._config.entities:Object.keys(t.states).filter(t=>t.startsWith("sensor.")&&this._isDevice(t)).sort((t,e)=>this._name(t).localeCompare(this._name(e))):[]}_isDevice(t){const e=this.hass?.entities?.[t];if(e?.platform)return e.platform===_t;const i=this.hass?.states[t]?.attributes??{};return"climate_entity"in i&&"timer_ends_at"in i}_name(t){const e=this.hass,i=e.devices?.[e.entities?.[t]?.device_id??""],r=e.states[e.states[t]?.attributes.climate_entity];return i?.name_by_user||i?.name||r?.attributes.friendly_name||e.states[t]?.attributes.friendly_name||t}async _call(t,e,i){if(this.hass&&!this._busy){this._busy=t,this._error="";try{await this.hass.callService(_t,e,i,{entity_id:t})}catch(t){this._error=t?.message??String(t)}finally{this._busy=null}}}_toggle(t){this._open=this._open===t?null:t,this._confirm=null,this._tune=null}_toggleTune(t,e){this._open=null,this._confirm=null,this._tune!==t?(this._tune=t,this._tuneValue=this._stepped(t,e,0)):this._tune=null}_setTemperature(t,e){this._tune=null,this._call(t,"set_temperature",{temperature:this._tuneValue,save:e})}_start(t,e){this._confirm=null,this._open=null,this._call(t,"start_timer",{minutes:e})}async _stop(t){await this._call(t,"cancel_timer"),this._confirm=null}_moreInfo(t){t&&this.dispatchEvent(new CustomEvent("hass-more-info",{detail:{entityId:t},bubbles:!0,composed:!0}))}render(){if(!this.hass)return L``;const t=this._t,e=this._entities;return L`
      <ha-card>
        ${this._config.title?L`<h1 class="title">${this._config.title}</h1>`:B}
        <div class="devices">
          ${e.length?e.map(t=>this._renderDevice(t)):L`<div class="message">${t.no_devices}</div>`}
        </div>
        ${this._error?L`<div class="error">${this._error}</div>`:B}
      </ha-card>
    `}_renderDevice(t){const e=this.hass,i=this._t,r=e.states[t];if(!r||!("climate_entity"in r.attributes))return L`<div class="device">
        <div class="message">${ht(i.not_found,{entity:t})}</div>
      </div>`;const s=r.attributes,o=s.climate_entity,n=e.states[o],a=this._name(t),l=function(t,e){if(!t)return 0;const i=Date.parse(t);return Number.isFinite(i)?Math.max(0,Math.ceil((i-e)/1e3)):0}(s.timer_ends_at,this._now),c=this._busy===t,h=this._open===t,d=s.calendar_ends_at?ht(i.event_until,{time:this._formatTime(s.calendar_ends_at)}):"",u=mt(s.calendar_starts_at,this._now),p=(m=n?.state,_=n?.attributes.hvac_action,"string"==typeof _?"off"!==_&&"idle"!==_:void 0!==m&&!["off","unavailable","unknown"].includes(m));var m,_;const f="number"==typeof s.temperature&&s.temperature!==this._tuneValue?`${i.temperature_save} · ${ht(i.comfort_now,{value:this._degrees(s.temperature)})}`:i.temperature_save,v=Number(n?.attributes.temperature??s.temperature_override??s.temperature);return L`<div class="device ${p?"active":""}">
      <div class="who" @click=${()=>this._moreInfo(o)}>
        ${s.device_icon?L`<ha-icon .icon=${s.device_icon}></ha-icon>`:n?L`<ha-state-icon .hass=${e} .stateObj=${n}></ha-state-icon>`:L`<ha-icon icon="mdi:thermostat"></ha-icon>`}
        <span class="names">
          <button class="name">${a}</button>
          <span class="sub">${this._summary(n,()=>this._toggleTune(t,v))}</span>
        </span>
        ${s.last_error?L`<ha-icon
                class="warn"
                icon="mdi:alert-circle-outline"
                title=${"unavailable"===s.last_error?i.unavailable:s.last_error}
              ></ha-icon>`:B}
      </div>
      <div class="side">
        ${l>0||d?L`<div class="when ${u?"live":""}">
                <div class="now">
                  ${l>0?L`<ha-icon class="clock" icon="mdi:timer-outline"></ha-icon>
                          <span class="left" title=${i.remaining}>${function(t){const e=t=>String(t).padStart(2,"0"),i=Math.floor(t/3600),r=Math.floor(t%3600/60),s=t%60;return i?`${i}:${e(r)}:${e(s)}`:`${r}:${e(s)}`}(l)}</span>`:L`<span class="left until">${d}</span>`}
                </div>
                ${d?L`<div class="event" title=${d}>
                        <ha-icon icon="mdi:calendar-clock"></ha-icon>
                        ${s.event_summary?L`<span>${s.event_summary}</span>`:B}
                      </div>`:B}
              </div>`:B}
        ${l>0?L`<button
                class="round stop"
                title=${i.stop}
                aria-label=${i.stop}
                ?disabled=${c}
                @click=${()=>{this._confirm=t,this._open=null,this._tune=null}}
              >
                <ha-icon icon="mdi:close"></ha-icon>
              </button>`:B}
        <button
          class="round pick ${h?"on":""}"
          style="--turn:${pt(l>0&&s.timer_minutes?s.timer_minutes:60)}turn"
          title=${i.start}
          aria-label=${i.start}
          aria-expanded=${h?"true":"false"}
          ?disabled=${c}
          @click=${()=>this._toggle(t)}
        >
          <ha-icon icon="mdi:timer-plus-outline"></ha-icon>
        </button>
      </div>
      ${h?L`<div class="hours">
              ${ut(this._config.durations).map(e=>{const r=function(t){if(t>=60&&t%30==0){const e=Math.floor(t/60);return{value:t%60?`${e}½`:String(e),unit:"h"}}return{value:String(t),unit:"min"}}(e),o="h"===r.unit?i.unit_h:i.unit_min,n=l>0&&s.timer_minutes===e;return L`<button
                  class="hour ${r.unit} ${function(t){return t>720}(e)?"twice":""} ${n?"on":""}"
                  style="--turn:${pt(e)}turn"
                  aria-label=${ht(i.start_for,{name:a,value:r.value,unit:o})}
                  aria-pressed=${n?"true":"false"}
                  ?disabled=${c}
                  @click=${()=>this._start(t,e)}
                >
                  <span>${r.value}</span><span class="unit">${o}</span>
                </button>`})}
            </div>`:B}
      ${this._tune===t?L`<div class="tune">
              <button
                class="round"
                title=${i.temperature_down}
                aria-label=${i.temperature_down}
                @click=${()=>this._tuneValue=this._stepped(t,this._tuneValue,-1)}
              >
                <ha-icon icon="mdi:minus"></ha-icon>
              </button>
              <span class="value" aria-live="polite">${this._degrees(this._tuneValue)}</span>
              <button
                class="round"
                title=${i.temperature_up}
                aria-label=${i.temperature_up}
                @click=${()=>this._tuneValue=this._stepped(t,this._tuneValue,1)}
              >
                <ha-icon icon="mdi:plus"></ha-icon>
              </button>
              ${"idle"!==r.state?L`<button
                      class="btn primary"
                      title=${i.temperature_now_hint}
                      ?disabled=${c}
                      @click=${()=>this._setTemperature(t,!1)}
                    >
                      ${i.temperature_now}
                    </button>`:B}
              <button
                class="round save"
                data-hint=${f}
                aria-label=${f}
                ?disabled=${c}
                @click=${()=>this._setTemperature(t,!0)}
              >
                <ha-icon icon="mdi:content-save-outline"></ha-icon>
              </button>
              ${"idle"===r.state?L`<button
                      class="round"
                      title=${i.temperature_cancel}
                      aria-label=${i.temperature_cancel}
                      @click=${()=>this._tune=null}
                    >
                      <ha-icon icon="mdi:close"></ha-icon>
                    </button>`:B}
            </div>`:B}
      ${l>0&&this._confirm===t?L`<div class="asking">
              <span class="question">${i.stop_question}</span>
              <button class="btn danger yes" ?disabled=${c} @click=${()=>this._stop(t)}>
                ${i.stop_yes}
              </button>
              <button class="btn no" @click=${()=>this._confirm=null}>${i.stop_no}</button>
            </div>`:B}
    </div>`}get _unit(){return this.hass?.config?.unit_system?.temperature??"°C"}_stepped(t,e,i){const r=this.hass?.states[t]?.attributes.temperature_step;return function(t,e,i){const r=Number.isFinite(t)?t:i.fallback,s=(String(i.step).split(".")[1]??"").length,o=Number((Math.round(r/i.step+e)*i.step).toFixed(s));return Math.min(i.max,Math.max(i.min,o))}(e,i,function(t,e){const i="°F"===t?{min:41,max:95,step:1,fallback:70}:{min:5,max:35,step:.5,fallback:21},r=Number(e);return Number.isFinite(r)&&r>0?{...i,step:r}:i}(this._unit,r))}_degrees(t){return"number"==typeof t?`${Math.round(10*t)/10} ${this._unit}`:""}_summary(t,e){if(!t)return B;const i=this._degrees(t.attributes.current_temperature),r=this._degrees(t.attributes.temperature),s=this.hass?.formatEntityState?.(t)??t.state,o=this._t;return L`${i?L`<span class="current">${i}</span> `:B}${r?L`${i?"→ ":""}<button
              class="target"
              title=${o.change_temperature}
              aria-label=${o.change_temperature}
              @click=${t=>{t.stopPropagation(),e()}}
            >
              ${r}
            </button>`:B}${s?`${i||r?" · ":""}${s}`:""}`}_formatTime(t){const e=new Date(t);if(Number.isNaN(e.getTime()))return t;const i=this.hass?.locale?.language??this.hass?.language;return e.toLocaleTimeString(i,{hour:"2-digit",minute:"2-digit"})}}vt.properties={hass:{attribute:!1},_config:{state:!0},_now:{state:!0},_confirm:{state:!0},_open:{state:!0},_busy:{state:!0},_tune:{state:!0},_tuneValue:{state:!0},_error:{state:!0}},vt.styles=((t,...e)=>{const r=1===t.length?t[0]:e.reduce((e,i,r)=>e+(t=>{if(!0===t._$cssResult$)return t.cssText;if("number"==typeof t)return t;throw Error("Value passed to 'css' function must be a 'css' function result: "+t+". Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.")})(i)+t[r+1],t[0]);return new s(r,t,i)})`
    :host {
      display: block;
    }
    ha-card {
      padding: 12px 16px;
    }
    .title {
      margin: 0 0 4px;
      font-size: 1.3em;
      font-weight: 500;
      color: var(--primary-text-color);
    }
    .device {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 8px 12px;
      padding: 10px 0;
    }
    .device + .device {
      border-top: 1px solid var(--divider-color, #444);
    }
    .who {
      flex: 1 1 100px;
      min-width: 0;
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 0;
      border: 0;
      background: none;
      font: inherit;
      color: var(--primary-text-color);
      text-align: left;
      cursor: pointer;
    }
    .who ha-state-icon,
    .who > ha-icon:first-child {
      flex: none;
      color: var(--state-icon-color, var(--secondary-text-color));
    }
    .device.active .who ha-state-icon,
    .device.active .who > ha-icon:first-child {
      color: var(--state-active-color, var(--primary-color, #03a9f4));
    }
    .names {
      min-width: 0;
      display: flex;
      flex-direction: column;
    }
    .name,
    .sub {
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
    .name {
      padding: 0;
      border: 0;
      background: none;
      font: inherit;
      font-weight: 500;
      color: inherit;
      text-align: left;
      cursor: pointer;
    }
    .sub {
      font-size: 0.85em;
      color: var(--secondary-text-color);
    }
    .sub .current {
      font-weight: 600;
      color: var(--primary-text-color);
    }
    /* The set point opens the temperature row: coloured under the mouse so
       it reads as clickable. */
    .target {
      padding: 0 2px;
      margin: 0 -2px;
      border: 0;
      border-radius: 4px;
      background: none;
      font: inherit;
      color: inherit;
      text-decoration: underline dotted;
      text-underline-offset: 3px;
      cursor: pointer;
    }
    .target:hover {
      color: var(--primary-color, #03a9f4);
      background: color-mix(in srgb, var(--primary-color, #03a9f4) 12%, transparent);
    }
    .warn {
      flex: none;
      --mdc-icon-size: 18px;
      color: var(--warning-color, #ffa600);
    }

    /* The durations, shown on a line of their own once asked for. */
    .hours {
      flex: 1 1 100%;
      box-sizing: border-box;
      display: flex;
      justify-content: flex-end;
      gap: 6px;
      padding: 4px;
    }
    .hour {
      --fill: var(--secondary-background-color, #2a2a2a);
      flex: 0 1 auto;
      width: 42px;
      min-width: 0;
      aspect-ratio: 1;
      padding: 0;
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 0.25em;
      border: 3px solid transparent;
      border-radius: 50%;
      font: inherit;
      font-size: 0.85em;
      font-weight: 600;
      line-height: 1;
      white-space: nowrap;
      color: var(--primary-text-color);
      /* The ring is the border: grey all round, the time on top, coloured
         from 12 o'clock as far as the hour hand travels in that time. */
      background:
        linear-gradient(var(--fill), var(--fill)) padding-box,
        conic-gradient(var(--primary-color, #03a9f4) var(--turn), var(--divider-color, #444) 0)
          border-box;
      cursor: pointer;
    }
    .hour:hover:not(:disabled) {
      --fill: color-mix(
        in srgb,
        var(--primary-color, #03a9f4) 22%,
        var(--secondary-background-color, #2a2a2a)
      );
    }
    /* Minutes do not fit beside their unit: the unit goes underneath. */
    .hour.min {
      flex-direction: column;
      gap: 1px;
    }
    .hour.min .unit {
      font-size: 0.75em;
      font-weight: 500;
    }
    /* More than once round the clock: a second ring outside the first. */
    .hour.twice {
      box-shadow:
        0 0 0 2px var(--fill),
        0 0 0 4px var(--primary-color, #03a9f4);
    }
    /* The timer that is running. */
    .hour.on {
      --fill: var(--primary-color, #03a9f4);
      color: var(--text-primary-color, #fff);
    }
    .hour.on:hover:not(:disabled) {
      --fill: color-mix(
        in srgb,
        var(--primary-color, #03a9f4) 80%,
        var(--primary-text-color, #fff)
      );
    }
    .hour:disabled {
      opacity: 0.45;
      cursor: default;
    }

    /* Right of the name: time left or the event's end with the event under
       it, stop, and the button that shows the durations. */
    .side {
      flex: none;
      margin-left: auto;
      display: flex;
      align-items: center;
      gap: 6px;
    }
    .when {
      min-width: 0;
      display: flex;
      flex-direction: column;
      align-items: flex-end;
    }
    .now {
      display: flex;
      align-items: center;
      gap: 6px;
    }
    .clock {
      --mdc-icon-size: 18px;
      color: var(--primary-color, #03a9f4);
    }
    .left {
      margin-right: 2px;
      font-weight: 600;
      font-variant-numeric: tabular-nums;
      color: var(--primary-color, #03a9f4);
    }
    .round {
      width: 32px;
      height: 32px;
      padding: 0;
      display: grid;
      place-items: center;
      border: 1px solid var(--divider-color, #444);
      border-radius: 50%;
      background: none;
      color: var(--secondary-text-color);
      cursor: pointer;
      --mdc-icon-size: 18px;
    }
    .stop:hover {
      color: var(--error-color, #db4437);
      border-color: currentColor;
    }
    /* The start button is a small clock face like the durations it opens:
       its ring shows one hour, or the timer that is running. */
    .pick {
      --fill: var(--card-background-color, #1c1c1c);
      width: 36px;
      height: 36px;
      border: 3px solid transparent;
      background:
        linear-gradient(var(--fill), var(--fill)) padding-box,
        conic-gradient(var(--primary-color, #03a9f4) var(--turn), var(--divider-color, #444) 0)
          border-box;
    }
    /* Under the mouse, open, and open under the mouse: three fills, so
       the hover still shows on an open button. */
    .pick:hover:not(:disabled),
    .pick.on {
      --fill: var(--secondary-background-color, #2a2a2a);
      color: var(--primary-color, #03a9f4);
    }
    .pick.on:hover:not(:disabled) {
      --fill: color-mix(
        in srgb,
        var(--primary-color, #03a9f4) 22%,
        var(--secondary-background-color, #2a2a2a)
      );
    }
    /* The temperature row: − value + and what to do with it. */
    .tune {
      flex: 1 1 100%;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: flex-end;
      gap: 6px 4px;
    }
    .tune .round {
      width: 28px;
      height: 28px;
    }
    /* Wide enough for "21.5 °C", so − does not move between 21 and 21.5. */
    .tune .value {
      min-width: 7ch;
      padding: 0 2px;
      white-space: nowrap;
      text-align: center;
      font-weight: 600;
      font-variant-numeric: tabular-nums;
      color: var(--primary-text-color);
    }
    .tune .round:hover {
      color: var(--primary-color, #03a9f4);
      border-color: currentColor;
    }
    .tune .btn {
      padding: 5px 10px;
    }
    .tune .value + .round {
      margin-right: 4px;
    }
    .round.save {
      position: relative;
      font: inherit;
    }
    .round.save::after {
      content: attr(data-hint);
      position: absolute;
      bottom: calc(100% + 4px);
      right: 0;
      padding: 2px 8px;
      border-radius: 8px;
      background: var(--secondary-background-color, #2a2a2a);
      color: var(--primary-text-color);
      font-size: 0.8em;
      white-space: nowrap;
      pointer-events: none;
      z-index: 1;
      opacity: 0;
      transition: opacity 0.15s;
    }
    .round.save:hover::after,
    .round.save:focus-visible::after {
      opacity: 1;
    }
    .btn.primary {
      border-color: var(--primary-color, #03a9f4);
      background: var(--primary-color, #03a9f4);
      color: var(--text-primary-color, #fff);
    }
    /* A filled button lightens under the mouse. */
    .btn.primary:hover:not(:disabled) {
      background: color-mix(
        in srgb,
        var(--primary-color, #03a9f4) 80%,
        var(--primary-text-color, #fff)
      );
    }
    .btn.danger:hover:not(:disabled) {
      background: color-mix(
        in srgb,
        var(--error-color, #db4437) 80%,
        var(--primary-text-color, #fff)
      );
    }
    /* The question takes a line of its own, so nothing beside it moves. */
    .asking {
      flex: 1 1 100%;
      display: flex;
      align-items: center;
      justify-content: flex-end;
      gap: 6px;
    }
    /* On a phone the question wraps, the two answers stay side by side. */
    .question {
      flex: 0 1 auto;
      text-align: right;
      color: var(--primary-text-color);
      font-weight: 500;
    }
    .btn {
      flex: none;
    }
    .btn {
      padding: 6px 12px;
      border: 1px solid var(--divider-color, #444);
      border-radius: 16px;
      background: none;
      font: inherit;
      font-size: 0.95em;
      color: var(--primary-text-color);
      cursor: pointer;
    }
    .btn:hover:not(:disabled) {
      background: var(--secondary-background-color, #2a2a2a);
    }
    .btn.danger {
      border-color: var(--error-color, #db4437);
      background: var(--error-color, #db4437);
      color: var(--text-primary-color, #fff);
    }
    .btn:disabled,
    .round:disabled {
      opacity: 0.45;
      cursor: default;
    }
    /* Pressed: smaller and more coloured than under the mouse. It starts at
       once and fades on release, so that a short tap shows too. */
    button {
      transition:
        transform 0.25s,
        color 0.25s,
        background-color 0.25s;
    }
    button:active:not(:disabled) {
      transform: scale(0.9);
      transition-duration: 0s;
    }
    .name:active {
      color: var(--primary-color, #03a9f4);
    }
    .target:active,
    .round:active:not(:disabled),
    .btn:active:not(:disabled) {
      background-color: color-mix(in srgb, var(--primary-color, #03a9f4) 40%, transparent);
      color: var(--primary-text-color);
    }
    .stop:active:not(:disabled) {
      background-color: color-mix(in srgb, var(--error-color, #db4437) 40%, transparent);
    }
    .hour:active:not(:disabled),
    .pick:active:not(:disabled),
    .pick.on:active:not(:disabled) {
      --fill: color-mix(
        in srgb,
        var(--primary-color, #03a9f4) 50%,
        var(--secondary-background-color, #2a2a2a)
      );
      color: var(--primary-text-color);
    }
    .hour.on:active:not(:disabled) {
      --fill: color-mix(in srgb, var(--primary-color, #03a9f4) 65%, #000);
      color: var(--text-primary-color, #fff);
    }
    .btn.primary:active:not(:disabled) {
      background-color: color-mix(in srgb, var(--primary-color, #03a9f4) 65%, #000);
      color: var(--text-primary-color, #fff);
    }
    .btn.danger:active:not(:disabled) {
      background-color: color-mix(in srgb, var(--error-color, #db4437) 65%, #000);
      color: var(--text-primary-color, #fff);
    }
    .name:focus-visible,
    .target:focus-visible,
    .hour:focus-visible,
    .round:focus-visible,
    .btn:focus-visible {
      outline: 2px solid var(--primary-color, #03a9f4);
      outline-offset: 3px;
    }

    .event {
      margin-right: 2px;
      display: flex;
      align-items: center;
      gap: 4px;
      font-size: 0.8em;
      color: var(--secondary-text-color);
      --mdc-icon-size: 14px;
    }
    /* Blue while the device warms up for the event, green once the event
       has started. */
    .live .until,
    .live .event ha-icon {
      color: var(--thermostats-timers-live-color, oklab(0.848 -0.145 0.044));
    }
    /* A long event name must not push the device's name out. */
    .event span {
      max-width: 9em;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
    .message {
      padding: 8px 0;
      color: var(--secondary-text-color);
    }
    .error {
      margin-top: 8px;
      color: var(--error-color, #db4437);
    }
  `;class gt extends ot{constructor(){super(...arguments),this._config={}}setConfig(t){this._config=t}render(){const t=ct(this.hass?.locale?.language??this.hass?.language),e={title:t.editor_title,entities:t.editor_entities,durations:t.editor_durations},i=[{name:"title",selector:{text:{}}},{name:"entities",selector:{entity:{multiple:!0,reorder:!0,filter:{integration:_t,domain:"sensor"}}}},{name:"durations",selector:{text:{}}}],r={...this._config,durations:ut(this._config.durations).join(", ")};return L`<ha-form
      .hass=${this.hass}
      .data=${r}
      .schema=${i}
      .computeLabel=${t=>e[t.name]??t.name}
      @value-changed=${this._changed}
    ></ha-form>`}_changed(t){t.stopPropagation();const e=t.detail.value,i={...e,durations:(r=String(e.durations??""),ut(r.split(/[\s,;]+/).filter(Boolean)))};var r;i.durations.join()===dt.join()&&delete i.durations,i.entities?.length||delete i.entities,i.title||delete i.title,this.dispatchEvent(new CustomEvent("config-changed",{detail:{config:i},bubbles:!0,composed:!0}))}}gt.properties={hass:{attribute:!1},_config:{state:!0}},customElements.get(ft)||customElements.define(ft,vt),customElements.get(`${ft}-editor`)||customElements.define(`${ft}-editor`,gt);const $t=ct("en"),bt=window.customCards??=[];bt.some(t=>t.type===ft)||bt.push({type:ft,name:$t.card_name,description:$t.card_description,preview:!1,documentationURL:"https://github.com/nmatei/ha-thermostats-timers"});
