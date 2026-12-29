import datos from './arrabal.json' with {type:'json'};

export const amuletos=datos.amuletos;
export const guardias=datos.guardias.map(g=>{
  const tipo=g.tipo;
  if(tipo!=='recluta' && tipo!=='veterano')throw Error('Tipo de guardia desconocido');
  return {...g,tipo} as const;
});
