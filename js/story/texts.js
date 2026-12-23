// Every religious sentence of the game, with its source. The author checks this list before publishing.
// Bible: the Romanian Orthodox text (bibliaortodoxa.ro). At most eight words in a sentence.
//
// needs: the thing the child puts in the globe before the pictures that follow.
export const STORIES = {
  1: {
    title: 'Buna Vestire',
    things: ['wing', 'house', 'scroll'],
    steps: [
      { needs: 'wing', ask: 'Cine a venit din cer?', scenes: [
        { picture: 1, text: 'Dumnezeu l-a trimis pe îngerul Gavriil în Nazaret.', from: 'Luca 1, 26' }] },
      { needs: 'house', ask: 'Unde a mers îngerul?', scenes: [
        { picture: 2, text: 'Acolo locuia Fecioara Maria, logodită cu dreptul Iosif.', from: 'Luca 1, 27; Matei 1, 19' }] },
      { needs: 'scroll', ask: 'Ce i-a spus îngerul Mariei?', scenes: [
        { picture: 3, text: '„Bucură-te, ceea ce ești plină de har!”', from: 'Luca 1, 28' },
        { picture: 3, text: '„Vei naște Fiu și-L vei chema Iisus.”', from: 'Luca 1, 31' },
        { picture: 4, text: '„Fie mie după cuvântul tău!”, a răspuns Maria.', from: 'Luca 1, 38' }] },
    ],
    names: { wing: 'Aripa îngerului', house: 'Casa din Nazaret', scroll: 'Vestea' },
  },
};
