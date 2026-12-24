// Every religious sentence of the game, with its source. The author checks this list before publishing.
// Bible: the Romanian Orthodox text (bibliaortodoxa.ro). At most eight words in a sentence.
//
// needs: the thing the child puts in the globe before the pictures that follow.
// The whole story, in its order, for the top of the last tree.
export const ORDER = [
  { tree: 1, picture: 3, text: 'Îngerul Gavriil i-a dat vestea Mariei.', from: 'Luca 1, 26-31' },
  { tree: 2, picture: 3, text: 'Iosif și Maria au plecat la Betleem.', from: 'Luca 2, 4-5' },
  { tree: 3, picture: 3, text: 'Nu mai era loc de găzduire.', from: 'Luca 2, 7' },
  { tree: 4, picture: 1, text: 'S-a născut Iisus!', from: 'Luca 2, 7' },
  { tree: 5, picture: 2, text: 'Îngerul le-a dat vestea păstorilor.', from: 'Luca 2, 9-11' },
  { tree: 6, picture: 4, text: 'Steaua i-a condus pe magi.', from: 'Matei 2, 9' },
  { tree: 7, picture: 2, text: 'Magii I s-au închinat.', from: 'Matei 2, 11' },
  { tree: 8, picture: 2, text: 'Au plecat noaptea în Egipt.', from: 'Matei 2, 14' },
  { tree: 9, picture: 3, text: 'Au locuit în Nazaret.', from: 'Matei 2, 23' },
];
// The last words of the game.
export const LAST = [
  { text: '„Vi s-a născut azi Mântuitor: Hristos Domnul!”', from: 'Luca 2, 11' },
  { text: '„Slavă întru cei de sus lui Dumnezeu!”', from: 'Luca 2, 14' },
  { text: '„Și pe pământ pace!”', from: 'Luca 2, 14' },
];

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
  2: {
    title: 'Drumul spre Betleem',
    things: ['order', 'travel', 'city'],
    steps: [
      { needs: 'order', ask: 'Ce a trimis Cezarul?', scenes: [
        { picture: 1, text: 'Cezarul a poruncit ca toți să se înscrie.', from: 'Luca 2, 1' }] },
      { needs: 'travel', ask: 'Ce iei cu tine la drum?', scenes: [
        { picture: 2, text: 'Fiecare mergea să se înscrie în cetatea lui.', from: 'Luca 2, 3' },
        { picture: 3, text: 'Iosif și Maria au plecat din Nazaret.', from: 'Luca 2, 4-5' }] },
      { needs: 'city', ask: 'Unde trebuiau să ajungă?', scenes: [
        { picture: 4, text: 'Drumul lor ducea la Betleem, cetatea lui David.', from: 'Luca 2, 4' }] },
    ],
    names: { order: 'Porunca', travel: 'Traista', city: 'Betleemul' },
  },
  3: {
    title: 'Nu mai era loc',
    things: ['gate', 'hourglass', 'door'],
    steps: [
      { needs: 'gate', ask: 'Pe unde intri într-o cetate?', scenes: [
        { picture: 1, text: 'Iosif și Maria au ajuns la Betleem.', from: 'Luca 2, 4-6' }] },
      { needs: 'hourglass', ask: 'Ce arată că trece vremea?', scenes: [
        { picture: 2, text: 'A venit vremea ca Maria să nască.', from: 'Luca 2, 6' }] },
      { needs: 'door', ask: 'Unde bați când cauți adăpost?', scenes: [
        { picture: 3, text: 'Dar nu mai era loc de găzduire.', from: 'Luca 2, 7' }] },
    ],
    names: { gate: 'Poarta cetății', hourglass: 'Clepsidra', door: 'Ușa închisă' },
  },
  4: {
    title: 'Nașterea Domnului',
    song: 'nativity',
    things: ['swaddle', 'manger', 'prophecy'],
    steps: [
      { needs: 'swaddle', ask: 'Cu ce este înfășat un prunc?', scenes: [
        { picture: 1, text: 'Maria L-a născut pe Fiul ei, Iisus.', from: 'Luca 2, 7; Matei 1, 25' },
        { picture: 1, text: 'Apoi Maria L-a înfășat.', from: 'Luca 2, 7' }] },
      { needs: 'manger', ask: 'Unde L-a culcat Maria?', scenes: [
        { picture: 2, text: 'L-a culcat în iesle.', from: 'Luca 2, 7' }] },
      { needs: 'prophecy', ask: 'Ce scrisese proorocul despre El?', scenes: [
        { picture: 3, text: '„Vor chema numele Lui Emanuel.”', from: 'Matei 1, 23' },
        { picture: 3, text: 'Emanuel înseamnă: „Cu noi este Dumnezeu”.', from: 'Matei 1, 23' }] },
    ],
    names: { swaddle: 'Scutecele', manger: 'Ieslea', prophecy: 'Cartea proorocului' },
  },
  5: {
    title: 'Îngerii și păstorii',
    things: ['sheep', 'glory', 'manger'],
    steps: [
      { needs: 'sheep', ask: 'Ce păzeau păstorii noaptea?', scenes: [
        { picture: 1, text: 'Niște păstori își păzeau turma, noaptea, pe câmp.', from: 'Luca 2, 8' }] },
      { needs: 'glory', ask: 'Ce a strălucit în jurul lor?', scenes: [
        { picture: 2, text: 'A venit îngerul, iar slava Domnului a strălucit.', from: 'Luca 2, 9' },
        { picture: 2, text: '„Nu vă temeți! Vă vestesc o bucurie mare.”', from: 'Luca 2, 10' },
        { picture: 2, text: '„Vi s-a născut azi Mântuitor: Hristos Domnul!”', from: 'Luca 2, 11' }] },
      { needs: 'manger', ask: 'Unde aveau să-L găsească pe Prunc?', scenes: [
        { picture: 3, text: 'Mulți îngeri Îl lăudau pe Dumnezeu:', from: 'Luca 2, 13' },
        { picture: 3, text: '„Slavă întru cei de sus lui Dumnezeu!”', from: 'Luca 2, 14' },
        { picture: 4, text: 'Păstorii au venit și L-au găsit pe Prunc.', from: 'Luca 2, 16' }] },
    ],
    names: { sheep: 'Oița', glory: 'Lumina', manger: 'Ieslea' },
  },
  6: {
    title: 'Magii pornesc la drum',
    things: ['star', 'jerusalem', 'book'],
    steps: [
      { needs: 'star', ask: 'Ce au văzut magii pe cer?', scenes: [
        { picture: 1, text: 'Magii au văzut la Răsărit steaua Lui.', from: 'Matei 2, 1-2' }] },
      { needs: 'jerusalem', ask: 'În ce cetate au ajuns întâi?', scenes: [
        { picture: 2, text: 'Au venit la Ierusalim și au întrebat:', from: 'Matei 2, 1-2' },
        { picture: 2, text: '„Unde este regele Cel ce S-a născut?”', from: 'Matei 2, 2' }] },
      { needs: 'book', ask: 'Unde era scris locul Nașterii?', scenes: [
        { picture: 3, text: 'Proorocul scrisese: în Betleemul Iudeii.', from: 'Matei 2, 5-6' },
        { picture: 4, text: 'Magii au plecat, iar steaua mergea înaintea lor.', from: 'Matei 2, 9' },
        { picture: 4, text: 'Când au văzut steaua, s-au bucurat foarte mult.', from: 'Matei 2, 10' }] },
    ],
    names: { star: 'Steaua', jerusalem: 'Ierusalimul', book: 'Cartea proorocului' },
  },
  7: {
    title: 'Darurile magilor',
    things: ['gold', 'incense', 'myrrh'],
    steps: [
      { needs: 'gold', ask: 'Care dar este aurul?', scenes: [
        { picture: 1, text: 'Steaua a stat deasupra, unde era Pruncul.', from: 'Matei 2, 9' },
        { picture: 2, text: 'Au văzut Pruncul cu Maria, mama Lui.', from: 'Matei 2, 11' }] },
      { needs: 'incense', ask: 'Care dar este tămâia? Ea scoate fum.', scenes: [
        { picture: 2, text: 'Magii s-au închinat Lui.', from: 'Matei 2, 11' }] },
      { needs: 'myrrh', ask: 'Care dar este smirna? E în vas.', scenes: [
        { picture: 3, text: 'I-au adus daruri: aur, tămâie și smirnă.', from: 'Matei 2, 11' },
        { picture: 4, text: 'Apoi s-au dus acasă pe alt drum.', from: 'Matei 2, 12' }] },
    ],
    names: { gold: 'Aurul', incense: 'Tămâia', myrrh: 'Smirna' },
  },
  8: {
    title: 'Fuga în Egipt',
    things: ['wing', 'moon', 'palm'],
    steps: [
      { needs: 'wing', ask: 'Cine i-a vorbit lui Iosif în vis?', scenes: [
        { picture: 1, text: 'Îngerul i-a vorbit lui Iosif în vis:', from: 'Matei 2, 13' },
        { picture: 1, text: '„Ia Pruncul și pe mama Lui!”', from: 'Matei 2, 13' },
        { picture: 1, text: '„Fugi în Egipt și stai acolo!”', from: 'Matei 2, 13' }] },
      { needs: 'moon', ask: 'Când au plecat ei la drum?', scenes: [
        { picture: 2, text: 'Iosif s-a sculat noaptea.', from: 'Matei 2, 14' },
        { picture: 2, text: 'A luat Pruncul și pe mama Lui.', from: 'Matei 2, 14' }] },
      { needs: 'palm', ask: 'Unde cresc palmieri?', scenes: [
        { picture: 3, text: 'Au plecat în Egipt.', from: 'Matei 2, 14' },
        { picture: 4, text: 'Au stat acolo până la moartea lui Irod.', from: 'Matei 2, 15' }] },
    ],
    names: { wing: 'Aripa îngerului', moon: 'Noaptea', palm: 'Palmierul' },
  },
  9: {
    title: 'Întoarcerea în Nazaret',
    things: ['sandals', 'home', 'sprout'],
    steps: [
      { needs: 'sandals', ask: 'Cu ce pornești la drum?', scenes: [
        { picture: 1, text: 'Îngerul i-a vorbit iar lui Iosif în vis:', from: 'Matei 2, 19' },
        { picture: 1, text: '„Mergi în pământul lui Israel!”', from: 'Matei 2, 20' },
        { picture: 2, text: 'Iosif a luat Pruncul și pe mama Lui.', from: 'Matei 2, 21' }] },
      { needs: 'home', ask: 'Unde locuiește o familie?', scenes: [
        { picture: 3, text: 'Au venit și au locuit în Nazaret.', from: 'Matei 2, 23' }] },
      { needs: 'sprout', ask: 'Ce crește puțin câte puțin?', scenes: [
        { picture: 4, text: 'Copilul creștea și Se întărea cu duhul.', from: 'Luca 2, 40' },
        { picture: 4, text: 'Harul lui Dumnezeu era asupra Lui.', from: 'Luca 2, 40' }] },
    ],
    names: { sandals: 'Sandalele', home: 'Casa', sprout: 'Planta care crește' },
  },
};
