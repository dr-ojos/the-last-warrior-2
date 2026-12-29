// Lo que la Capital del Dragón cambia en las reglas de la senda: quién llega a cada explanada y cómo se llaman las cosas.
import type { Relato } from './dragon.ts';

export const RELATO_CAPITAL: Relato = {
  refuerzos: {
    'Mirador de las Nubes': [['veterano']],
    'Parque de los Cerezos': [['veterano', 'recluta']],
    'Corazón del Puente': [['veterano', 'recluta']],
    'Patio del Gran Farol': [['veterano', 'veterano']],
    'Plaza del Rayo': [['veterano', 'veterano']],
    'El Gran Cruce': [['campeon']],
    'Nudo del Cielo': [['campeon']],
    'Umbral de la Torre': [['campeon', 'recluta']],
  },
  oleadas: [['veterano', 'veterano', 'recluta'], ['campeon', 'recluta'], ['kurogane']],
  puerta: 'la Puerta del Cielo', arena: 'Azotea del Dragón', amuleto: 'Amuleto de la ciudad', explanada: 'Explanada conquistada', desde: 45,
};
