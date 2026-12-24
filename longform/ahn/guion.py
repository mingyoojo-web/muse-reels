# Historia real: Corea - video largo 1: "Ahn Jung-geun". Un solo relato, escrito en español (no traducido), sin resúmenes ni avances de episodio.
# Línea: (id, subtítulo, hechos, texto para la voz si es distinto, pausa después en segundos, voz)
# Nombres para la voz (probados con reconocedor de voz el 2026-12-16): "An Yung-gun" completo, nunca justo después de "a"; "Hirobumi Ito"; "Jarbín".
AN = 'An Yung-gun'
L = []
def l(i, cap, facts, say=None, gap=.45, v='n'): L.append(dict(id=i, cap=cap, facts=facts, say=say or cap, gap=gap, v=v))
def cap(n, title): L.append(dict(chapter=n, title=title))

# ---- 0. Apertura -------------------------------------------------------------------------------------------------
cap(0, 'Harbin, 1909')
l('a1', 'Son las nueve y media de la mañana. En la estación de Harbin, los soldados rusos forman en fila para recibir a un invitado.', 'A01',
  'Son las nueve y media de la mañana. En la estación de Jarbín, los soldados rusos forman en fila para recibir a un invitado.')
l('a2', 'Entre la multitud espera un coreano de treinta años. Bajo la ropa esconde una pistola.', 'A05 A36')
l('a3', 'Ha venido a matar a ese invitado. Y tiene un problema: no sabe bien qué cara tiene.', 'A17')
l('a4', 'En unos segundos sonarán los disparos. Tres balas darán en el blanco.', 'A01', gap=2.6)
l('a5', 'Corea lo llama héroe. El gobierno de Japón lo ha llamado criminal.', 'A68', gap=.6)
l('a6', 'Pero esas dos palabras no cuentan toda la historia.', '')
l('a7', 'No cuentan que una vez perdonó a sus enemigos, y lo pagó muy caro.', 'A48 A49')
l('a8', 'No cuentan que, condenado a muerte, escribía un libro sobre la paz.', 'A28')
l('a9', 'Ni que su tumba, hasta hoy, está vacía.', 'A08 A66', gap=.9)
l('a10', 'Esta es la historia real de Ahn Jung-geun.', '', f'Esta es la historia real de {AN}.', gap=4.8)
# ---- 1 -----------------------------------------------------------------------------------------------------------
cap(1, 'El niño de las siete estrellas')
l('b1', 'Para entender esos disparos, hay que volver treinta años atrás.', '')
l('b2', '1879. En Haeju, en la costa oeste de Corea, nace un niño con siete lunares en el pecho y el vientre.', 'A06 A39',
  'Mil ochocientos setenta y nueve. En Jeyu, en la costa oeste de Corea, nace un niño con siete lunares en el pecho y el vientre.')
l('b3', 'A su familia le recuerdan las siete estrellas de la Osa Mayor. Por eso, de niño, lo llaman Eung-chil: el que responde a las siete.', 'A39',
  'A su familia le recuerdan las siete estrellas de la Osa Mayor. Por eso, de niño, lo llaman Ung-chil: el que responde a las siete.')
l('b4', 'Crece entre montañas. Le gusta cazar, y dispara muy bien. Recuerda ese detalle.', 'A40')
l('b5', 'De joven se bautiza como católico, con el nombre de Tomás.', 'A41', gap=1.2153)
l('b6', 'Pero mientras él se hace grande, su país se hace pequeño.', '')
l('b7', 'Japón quiere dominar Corea. Primero vence a China. Después vence a Rusia. Y Corea se queda sola.', 'A42', gap=1.0)
# ---- 2 -----------------------------------------------------------------------------------------------------------
cap(2, 'Soldados en el palacio')
l('c1', 'La primera señal llega en 1895. De madrugada, un grupo de japoneses armados entra en el palacio de Seúl.', 'A43',
  'La primera señal llega en mil ochocientos noventa y cinco. De madrugada, un grupo de japoneses armados entra en el palacio de Seúl.')
l('c2', 'Matan a la reina de Corea, y queman su cuerpo.', 'A43', gap=.7)
l('c3', 'Los acusados son juzgados en Japón. Todos quedan libres, por falta de pruebas.', 'A43', gap=.8)
l('c4', 'Diez años más tarde llega a Seúl este hombre: Hirobumi Itō, cuatro veces primer ministro de Japón. Y trae un tratado.', 'A44 A45',
  'Diez años más tarde llega a Seúl este hombre: Hirobumi Ito, cuatro veces primer ministro de Japón. Y trae un tratado.', gap=.8)
l('c6', 'Noviembre de 1905. Soldados japoneses rodean el palacio. Adentro, los ministros coreanos discuten durante cinco horas. Su respuesta es no.', 'A44',
  'Noviembre de mil novecientos cinco. Soldados japoneses rodean el palacio. Adentro, los ministros coreanos discuten durante cinco horas. Su respuesta es no.')
l('c7', 'Entonces Itō entra en la sala. Y les pregunta, uno por uno: ¿sí o no?', 'A44', 'Entonces Hirobumi Ito entra en la sala. Y les pregunta, uno por uno: ¿sí o no?', gap=.9)
l('c8', 'Esa noche, Corea pierde el derecho de hablar con el mundo. Desde ahora, Japón hablará por ella.', 'A44', gap=.6)
l('c9', 'En 1907 obligan al emperador a dejar el trono. Y disuelven su ejército.', 'A46', 'En mil novecientos siete obligan al emperador a dejar el trono. Y disuelven su ejército.')
l('c10', 'Un país sin voz. Y ahora, también, sin soldados.', '', gap=1.1)
# ---- 3 -----------------------------------------------------------------------------------------------------------
cap(3, 'El maestro que se hizo soldado')
l('d1', '¿Y qué hace Ahn Jung-geun, el joven cazador? Al principio, no toma un arma. Abre escuelas.', 'A47', f'¿Y qué hace {AN}, el joven cazador? Al principio, no toma un arma. Abre escuelas.')
l('d2', 'Vende las propiedades de su familia y funda dos. Para pagar la deuda de su país, entrega hasta las joyas de su esposa.', 'A47', gap=.7)
l('d4', 'Pero las escuelas no detienen a un imperio.', '', gap=.8)
l('d5', 'En 1907 deja su casa y cruza la frontera. En el extremo este de Rusia reúne a unos trescientos voluntarios. Ya no es maestro: es comandante.', 'A48',
  'En mil novecientos siete deja su casa y cruza la frontera. En el extremo este de Rusia reúne a unos trescientos voluntarios. Ya no es maestro: es comandante.')
l('d6', 'Verano de 1908. Sus hombres entran en Corea, atacan a los japoneses y capturan a unos diez soldados.', 'A48',
  'Verano de mil novecientos ocho. Sus hombres entran en Corea, atacan a los japoneses y capturan a unos diez soldados.')
l('d8', 'Sus compañeros se oponen, pero él decide dejarlos ir. La ley internacional, dice, protege a los prisioneros de guerra.', 'A48 A49', gap=.9)
l('d9', 'Es un gesto noble. Y es un desastre.', '')
l('d10', 'Los soldados liberados saben dónde está su tropa. El ejército japonés ataca por sorpresa, y la derrota es total.', 'A48', gap=.8)
l('d11', 'Ahn Jung-geun vuelve vivo de milagro, con unos pocos hombres.', 'A48', f'{AN} vuelve vivo de milagro, con unos pocos hombres.')
l('d12', 'Había perdonado a sus enemigos. Y había perdido a su ejército.', '', gap=1.2)
# ---- 4 -----------------------------------------------------------------------------------------------------------
cap(4, 'El pacto de los doce')
l('e1', 'Principios de 1909. Una posada en un pueblo ruso, cerca de Corea. Doce hombres cierran la puerta.', 'A22',
  'Principios de mil novecientos nueve. Una posada en un pueblo ruso, cerca de Corea. Doce hombres cierran la puerta.')
l('e2', 'Ya no tienen ejército. Casi no tienen país. Les queda un juramento.', '', gap=.8)
l('e3', 'Cada uno se corta la punta de un dedo: el anular de la mano izquierda.', 'A10')
l('e4', 'Y con esa sangre escriben, sobre la bandera de Corea, cuatro letras: Independencia de Corea.', 'A10 A23', gap=.9)
l('e5', 'Ahn Jung-geun promete matar a Hirobumi Itō. Se da tres años. Si no lo logra, pagará con su vida.', 'A21', f'{AN} promete matar a Hirobumi Ito. Se da tres años. Si no lo logra, pagará con su vida.', gap=.9)
l('e6', 'Esta es su mano. La huella es real: la dejó él mismo, con tinta, en la cárcel. Mira el cuarto dedo.', 'A34', gap=1.2)
l('e7', 'Se había dado tres años. No iba a necesitar ni uno.', 'A10 A01', gap=1.0)
# ---- 5 -----------------------------------------------------------------------------------------------------------
cap(5, 'Itō viene')
l('f1', 'Otoño de 1909. En Vladivostok, un periódico da la noticia: Itō viaja a Manchuria para reunirse con un ministro ruso.', 'A14 A15',
  'Otoño de mil novecientos nueve. En Vladivostok, un periódico da la noticia: Hirobumi Ito viaja a Manchuria para reunirse con un ministro ruso.')
l('f2', 'Ahn Jung-geun se ofrece de inmediato.', 'A38', f'{AN} se ofrece de inmediato.')
l('f3', 'Sube a un tren con un amigo, Woo Deok-sun. Su destino es Harbin: una ciudad china controlada por Rusia.', 'A38 A52',
  'Sube a un tren con un amigo, U Dok-sun. Su destino es Jarbín: una ciudad china controlada por Rusia.')
l('f6', 'Nadie sabe en qué estación bajará Itō. Por eso se separan: Woo Deok-sun lo esperará en una parada pequeña, y Ahn Jung-geun, en Harbin.', 'A54',
  f'Nadie sabe en qué estación bajará Hirobumi Ito. Por eso se separan: U Dok-sun lo esperará en una parada pequeña, y {AN}, en Jarbín.', gap=.9)
l('f7', 'Madrugada del 26 de octubre. En la parada pequeña, Woo Deok-sun quiere salir. La puerta está cerrada por fuera. Golpea. Nadie abre.', 'A54',
  'Madrugada del veintiséis de octubre. En la parada pequeña, U Dok-sun quiere salir. La puerta está cerrada por fuera. Golpea la puerta. Nadie abre.')
l('f8', 'Y el tren de Itō sigue su camino.', 'A54', 'Y el tren de Hirobumi Ito sigue su camino.', gap=.8)
l('f9', 'En Harbin, Ahn Jung-geun no sabe nada de esto. Ahora todo depende de él.', 'A16', f'En Jarbín, {AN} no sabe nada de esto. Ahora todo depende de él.', gap=1.1)
# ---- 6 -----------------------------------------------------------------------------------------------------------
cap(6, 'Nueve y media')
l('g1', 'Siete de la mañana. Ahn Jung-geun entra en la estación. Se hace pasar por periodista.', 'A16 A55', f'Siete de la mañana. {AN} entra en la estación. Se hace pasar por periodista.', gap=.8)
l('g2', 'Nueve en punto. Llega el tren especial.', 'A01', gap=1.6)
l('g3', 'Pero Itō no baja del tren. Durante media hora conversa dentro del vagón con el ministro ruso.', 'A56', 'Pero Hirobumi Ito no baja del tren. Durante media hora conversa dentro del vagón con el ministro ruso.', gap=1.2)
l('g4', 'Nueve y media. Se abre la puerta.', 'A01', gap=1.4)
l('g5', 'Varios japoneses caminan frente a los soldados. ¿Cuál de ellos es Itō?', 'A17', 'Varios japoneses caminan frente a los soldados. ¿Cuál de ellos es Hirobumi Ito?', gap=.9)
l('g6', 'Entonces lo ve. Adelante va un anciano pequeño, de barba blanca.', 'A18', gap=.8)
l('g7', 'Ahn Jung-geun da un paso al frente.', 'A01', f'{AN} da un paso al frente.', gap=4.4)
l('g8', 'Tres balas alcanzan al anciano.', 'A01', gap=.8)
l('g9', 'Pero, ¿y si se equivocó de hombre? Para estar seguro, dispara también a los japoneses que vienen detrás. Tres hombres quedan heridos.', 'A19', gap=.7)
l('g10', 'Un oficial ruso se lanza sobre él. Ahn Jung-geun no huye. Y grita tres veces, en ruso:', 'A57 A05', f'Un oficial ruso se lanza sobre él. {AN} no huye. Y grita tres veces, en ruso.', gap=5.4)
l('g11', 'El anciano muere media hora después. Sí: era Itō.', 'A20', 'El anciano muere media hora después. Sí: era Hirobumi Ito.', gap=1.2)
l('g13', '¿Y el hombre que disparó? Lo primero que hace es rezar.', 'A41', gap=1.3)
# ---- 7 -----------------------------------------------------------------------------------------------------------
cap(7, 'Quince razones')
l('h1', 'Rusia lo entrega a Japón. Lo encierran en la prisión de Lüshun, el antiguo Puerto Arturo.', 'A05 A13', 'Rusia lo entrega a Japón. Lo encierran en la prisión de Lushún, el antiguo Puerto Arturo.')
l('h2', 'En el interrogatorio no pide perdón. Entrega una lista, escrita por él: quince razones para matar a Itō.', 'A26',
  'En el interrogatorio no pide perdón. Entrega una lista, escrita por él: quince razones para matar a Hirobumi Ito.', gap=.6)
l('h3', 'La primera: el asesinato de la reina de Corea. La segunda: el tratado de 1905.', 'A26', 'La primera: el asesinato de la reina de Corea. La segunda: el tratado de mil novecientos cinco.', gap=.9)
l('h4', 'Febrero de 1910. Comienza el juicio. El juez es japonés. El fiscal es japonés. Y su abogado defensor, también.', 'A24 A59',
  'Febrero de mil novecientos diez. Comienza el juicio. El juez es japonés. El fiscal es japonés. Y su abogado defensor, también.', gap=.8)
l('h5', 'Él se defiende con una sola idea. No es un asesino, dice: es un soldado. Y ahora es un prisionero de guerra.', 'A12 A25', gap=.7)
l('h6', 'En 1908, él respetó esa ley con los soldados japoneses. Ahora pide lo mismo para él.', 'A48', 'En mil novecientos ocho, él respetó esa ley con los soldados japoneses. Ahora pide lo mismo para él.')
l('h7', 'La respuesta es no.', '', gap=.9)
l('h8', 'El juicio dura una semana. El 14 de febrero, el tribunal dicta la sentencia: muerte.', 'A07 A24', 'El juicio dura una semana. El catorce de febrero, el tribunal dicta la sentencia: muerte.', gap=1.5)
# ---- 8 -----------------------------------------------------------------------------------------------------------
cap(8, 'El guardia')
l('i1', 'Y entonces, en la cárcel, pasa algo que nadie esperaba. Sus enemigos empiezan a admirarlo.', 'A60')
l('i2', 'Le llevan papel, tinta y pinceles: quieren su caligrafía. Escribe unas doscientas obras, y las firma con la palma de la mano.', 'A32 A34')
l('i3', 'Uno de los heridos en Harbin diría, años después, que Ahn Jung-geun era el hombre más admirable que había conocido.', 'A33',
  f'Uno de los heridos en Jarbín diría, años después, que {AN} era el hombre más admirable que había conocido.', gap=.8)
l('i4', 'Y hay un guardia, un gendarme japonés, que lo vigila en su celda. Se llama Toshichi Chiba. No olvides su nombre.', 'A61', gap=1.2)
# ---- 9 -----------------------------------------------------------------------------------------------------------
cap(9, 'La ropa blanca')
l('j1', '¿Debe apelar la sentencia? La respuesta llega de su madre.', 'A27', gap=.7)
l('j2', 'Ella no va a verlo. Envía a sus otros dos hijos con un mensaje. Según se cuenta, le pide que no suplique por su vida.', 'A27 A62', gap=.7)
l('j3', 'Y le manda un traje blanco, cosido por ella misma. Es la ropa para su último día.', 'A27 A29', gap=1.4)
l('j4', 'Ahn Jung-geun no apela.', 'A27', f'Y {AN} no apela.', gap=1.2)
# ---- 10 ----------------------------------------------------------------------------------------------------------
cap(10, 'El libro sin terminar')
l('k1', 'Solo pide tiempo: un mes más, para terminar un libro.', 'A28', gap=.6)
l('k2', '¿De qué escribe un hombre condenado por matar? De la paz.', 'A28', gap=.8)
l('k3', 'Imagina a Corea, China y Japón como iguales, con un consejo común, un banco común y hasta una misma moneda.', 'A63')
l('k4', 'Lo propone en 1910. El euro tardaría casi noventa años en nacer.', 'A63', 'Lo propone en mil novecientos diez. El euro tardaría casi noventa años en nacer.', gap=.8)
l('k5', 'El libro iba a tener cinco partes. No le dan el tiempo. Solo termina dos.', 'A64', gap=1.4)
# ---- 11 ----------------------------------------------------------------------------------------------------------
cap(11, '26 de marzo')
l('m1', '26 de marzo de 1910. Está lloviendo.', 'A65', 'Veintiséis de marzo de mil novecientos diez. Está lloviendo.', gap=.8)
l('m2', 'Ahn Jung-geun se pone la ropa que cosió su madre.', 'A29 A65', f'{AN} se pone la ropa que cosió su madre.', gap=.8)
l('m3', 'Minutos antes de salir, toma el pincel por última vez. Escribe una frase para Chiba, su guardia:', 'A61', 'Minutos antes de salir, toma el pincel por última vez. Escribe una frase para Chiba, su guardia.', gap=.5)
l('m4', '«Entregarse por la patria es el deber de un soldado».', 'A61', 'Entregarse por la patria es el deber de un soldado.', gap=1.3, v='q')
l('m5', 'Sus últimas palabras no son de odio. Pide que Corea y Japón trabajen juntos por la paz de Oriente.', 'A30 A65', gap=.8)
l('m6', 'Y reza unos minutos, en silencio.', 'A65', gap=4.2)
l('m7', 'A las diez y cuarto de la mañana, todo ha terminado. Tenía treinta años.', 'A65 A06', gap=.8)
l('m9', 'Esa misma noche, los funcionarios del juicio celebran con una cena.', 'A31', gap=.9)
l('m10', 'Y cinco meses después, en agosto, Japón se queda con Corea. Los tres disparos no la salvaron.', 'A03 A67', gap=1.8)
# ---- 12 ----------------------------------------------------------------------------------------------------------
cap(12, 'La tumba vacía')
l('n1', 'Ahn Jung-geun había dejado un último deseo:', 'A11', f'{AN} había dejado un último deseo.', gap=.5)
l('n2', '«Cuando Corea sea libre, lleven mis huesos a casa. Y si el grito de la independencia llega al cielo, bailaré y gritaré: ¡viva!».', 'A11 A66',
  'Cuando Corea sea libre, lleven mis huesos a casa. Y si el grito de la independencia llega al cielo, bailaré y gritaré: ¡viva!', gap=1.0, v='q')
l('n3', 'Y en 1945, Corea por fin es libre.', 'A67', 'Y en mil novecientos cuarenta y cinco, Corea por fin es libre.', gap=3.2)
l('n4', 'Pero nadie sabía dónde lo habían enterrado exactamente. En 2006 lo buscaron juntas las dos Coreas. No encontraron nada.', 'A09 A35 A65',
  'Pero nadie sabía dónde lo habían enterrado exactamente. En dos mil seis lo buscaron juntas las dos Coreas. No encontraron nada.', gap=.8)
l('n5', 'En un parque de Seúl hay una tumba sin lápida. La hicieron para él en 1946. Todavía lo espera.', 'A66 A08', 'En un parque de Seúl hay una tumba sin lápida. La hicieron para él en mil novecientos cuarenta y seis. Todavía lo espera.', gap=1.3)
l('n6', '¿Y Chiba, el guardia? Guardó aquella caligrafía toda su vida. En 1979, su familia la devolvió a Corea.', 'A61', '¿Y Chiba, el guardia? Guardó aquella caligrafía toda su vida. En mil novecientos setenta y nueve, su familia la devolvió a Corea.', gap=.8)
l('n7', 'Hoy, en un templo de Japón, dos nombres están uno junto al otro: el del prisionero coreano, y el de su guardia japonés.', 'A61', gap=.9)
l('n8', 'Quizá esa era la paz que él quería escribir.', '', gap=2.0)
l('n9', '¿Héroe o criminal? Ahora conoces la historia. ¿Tú qué responderías? Te leo en los comentarios.', 'A68', gap=.8)
l('n10', 'Y si quieres verla en el cine, busca Harbin, de 2024. Esto es Historia real: Corea.', 'M01 M02',
  'Y si quieres verla en el cine, busca Jarbín, de dos mil veinticuatro. Esto es Historia real: Corea.', gap=8.0)
if __name__ == '__main__':
    n = [x for x in L if 'id' in x]; w = sum(len(x['say'].split()) for x in n); print(len(n), 'lines', w, 'spoken words', 'gaps', round(sum(x['gap'] for x in n), 1), 's')
