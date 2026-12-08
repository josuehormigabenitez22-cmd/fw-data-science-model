# FibraNova — ¿A quién llamamos primero?

Informe de una página para la Dirección de Clientes. Primero la conclusión; el detalle,
al final.

## El titular

**El modelo del 99 % de acierto era falso. La lista honesta sí funciona: de cada 100
llamadas a los primeros de la lista, unas 14 van a un cliente que se iba a ir. Llamando
al azar serían unas 3 o 4. Cada llamada rinde unas cuatro veces más.**

![De cada 100 llamadas, cuántas van a quien se iba a ir](../outputs/calls_chart.png)

## Lo que encontramos

1. **El contrato mensual es la mayor señal de riesgo.** El equipo de retención tenía
   razón: con contrato mensual se van el 11,6 %; con permanencia, el 1,1 %. Unas diez
   veces más.
2. **Los tickets de soporte pesan poco en nuestros datos.** Los que se fueron abrieron
   0,8 tickets de media en los tres meses anteriores; los que se quedaron, 0,7. Es una
   señal real (existe antes de la baja), pero aquí es débil.
3. **El 99 % usaba una columna tramposa.** `gestion_retencion` solo se marca cuando
   retención ya ha actuado sobre un cliente, es decir, cuando ya está de salida. El modelo
   no predecía: leía el pasado. Y esa columna ni siquiera existe para los clientes activos
   de hoy, así que con ella no se puede puntuar a nadie.
4. **Entregamos una lista ordenada por riesgo**: los 2.000 clientes de hoy (de 11.400)
   con más probabilidad de irse, en `outputs/risk_list.csv`.

## Por qué el modelo honesto vale más, aunque parezca peor

El modelo del 99 % acertaba porque miraba una marca que solo se pone cuando el cliente ya
se está yendo. Es como adivinar quién va a dejar la empresa mirando quién ha pedido ya el
finiquito. Además, esa marca no existe para los clientes de hoy, así que en la vida real
ese modelo no serviría para nada. El modelo honesto solo usa datos que sí tenemos de un
cliente activo (antigüedad, cuota, consumo, tickets y tipo de contrato). Su número es más
bajo, pero es real: un número modesto que se cumple vale más que uno espectacular que
falla el primer día.

## Recomendación

**Usad la lista honesta para ordenar las llamadas, empezando por los primeros.** No hay
que fiarse del «porcentaje de acierto» global: con tan pocas bajas, decir «no se va
nadie» ya acierta el 96 % de las veces.

## Lo que todavía no sabemos

- Estos datos dicen **quién se iba a ir**, no **cuántos se quedan gracias a la llamada**.
  Para saberlo hay que probarlo: llamar a una parte de la lista elegida al azar, no llamar
  a la otra y comparar cuántos se van en cada mitad (un test A/B).
- La lista no caza a todos: en la prueba, de 79 clientes que se iban, 24 quedaron fuera
  de los primeros puestos. Falla en unas seis de cada siete llamadas, pero acierta cuatro
  veces más que a bulto.

## Cómo se midió (solo si alguien lo pide)

- Se miró a los clientes activos el **31 de marzo de 2024** con sus datos de enero a
  marzo, y se comprobó quién se fue entre abril y junio (394 de 11.283, un 3,5 %).
- Se guardó un 20 % de esos clientes como prueba: el modelo no los vio al entrenar.
- En esa prueba se ordenó a los clientes por riesgo y se tomó la misma parte que cabe en
  la lista (17,5 %, los 396 primeros): 55 se iban de verdad (13,9 %, frente a un 3,5 % al
  azar). Esa medida es la **precisión en los N primeros**: de los N primeros de la lista,
  qué parte se iba de verdad.
- Para puntuar a los clientes de hoy se usaron los mismos datos, pero de abril a junio.
- Límites: solo hay seis meses de historia, la cuota es la de hoy y no hay un segundo
  periodo para volver a comprobar la lista.
