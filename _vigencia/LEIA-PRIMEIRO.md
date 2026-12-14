# Índice de vigência do acervo (uso do Claude)

Este diretório existe só no fork `advmikerosa/leis`. É o ponto de partida de qualquer consulta
de legislação ou precedente neste repositório: antes de abrir um arquivo do acervo, localizar a
norma aqui, conferir o status e só então ler o texto.

O acervo é cópia de terceiro (`ctresb/leis`), feita por conversão automática e OCR. Serve para
localizar e ler. A citação em peça continua exigindo conferência no texto compilado do Planalto
(ou no portal oficial do tribunal, para precedentes).

## Situação atual

<!-- ESTADO:INICIO -->
Índice gerado em **2026-12-13**, sobre o original `ctresb/leis` no commit `fffa1c0ef82f`.

| Índice | Normas | Vigentes ou ativas | Norma mais recente |
| --- | ---: | ---: | --- |
| Federal (leis) | 37.104 | 28.447 | 2026-10-09 |
| Federal (decretos) | 124.126 | 15.784 | 2026-10-14 |
| Santa Catarina | 51.199 | 41.062 | 2026-10-13 |
| Jurisprudência | 11.700 | 10.888 | 2026-09-15 |
| Tratados | 161 | 161 |  |
<!-- ESTADO:FIM -->

## Ordem de consulta

1. **Núcleo** (`nucleo.tsv`, tabela abaixo): normas de uso frequente, com caminho já resolvido.
2. **Índice da esfera** (TSV desta pasta): buscar por tipo e número; a primeira coluna diz o status.
3. **Arquivo da norma**: ler o cabeçalho YAML (`revogada`, `versao_texto`, `baixado_em`) e o texto.
4. **Confirmação oficial**: Planalto (texto compilado) para legislação; STF, STJ, TST, TJSC e TRF4
   para precedentes. Alteração posterior a `baixado_em` não está no acervo.

## Legenda de status (primeira coluna dos TSV)

| Status | Significado | Como usar |
| --- | --- | --- |
| `VIGENTE_COMPILADA` | Não revogada; texto compilado, com alterações incorporadas | Pode ler o artigo aqui; confirmar no Planalto antes de citar |
| `VIGENTE_ANOTADA` | Não revogada; texto anotado da ALESC (SC) | Idem, conferindo no site da ALESC |
| `ATIVA` | Súmula, tema ou precedente sem registro de cancelamento | Conferir a tese no portal do tribunal |
| `VIGENTE_ORIGINAL` | Não revogada, mas o texto é o **original** da publicação | **Atenção:** pode faltar alteração posterior; ler a redação vigente no Planalto |
| `SEM_INFO` | A fonte não informa se está revogada | Tratar como não verificada |
| `NAO_VIGENTE` | MP convertida, reeditada, rejeitada, prejudicada ou sem eficácia | Seguir para a lei de conversão ou a reedição |
| `CANCELADA` | Súmula ou tese cancelada, revogada ou superada | Só uso histórico, com sinalização expressa |
| `REVOGADA` | Revogada segundo a fonte | Só uso histórico ou intertemporal (redação à data dos fatos) |

Dentro de cada arquivo, as linhas vêm ordenadas por status (vigentes primeiro), depois por tipo e
data mais recente. Por isso o primeiro resultado de uma busca já tende a ser o vigente.

## Como buscar

Colunas: `status, tipo, numero, data, resumo, versao_texto, situacao_fonte, baixado_em, caminho`.

```bash
# Lei federal por número
grep -P '\tLei Ordinária\t13709\t' _vigencia/federal-leis.tsv
# Decreto-lei
grep -P '\tDecreto-Lei\t5452\t' _vigencia/federal-leis.tsv
# Tema por assunto, só os vigentes
grep -i 'superendividamento' _vigencia/federal-leis.tsv | grep '^VIGENTE'
# Súmula do STJ
grep -P '^\w+\tSTJ Súmula\t297\t' _vigencia/jurisprudencia.tsv
# Lei de SC por assunto
grep -i 'taxa de serviços judiciais' _vigencia/sc.tsv
```

Sem clone local, os mesmos arquivos podem ser lidos pela URL bruta:
`https://raw.githubusercontent.com/advmikerosa/leis/main/_vigencia/<arquivo>`.

## Arquivos

| Arquivo | Conteúdo |
| --- | --- |
| `nucleo.tsv` | Normas de uso frequente e status de cada uma (lista curada em `nucleo.json`) |
| `federal-leis.tsv` | Leis ordinárias, complementares e delegadas, decretos-lei, ECs e MPs |
| `federal-decretos.tsv` | Decretos federais (a fonte raramente informa revogação: maioria `SEM_INFO`) |
| `sc.tsv` | Legislação estadual de Santa Catarina (texto anotado da ALESC) |
| `jurisprudencia.tsv` | STF, STJ, TST, TNU, TRF4, TCU, STM: súmulas, temas e controle concentrado |
| `tratados.tsv` | Tratados internalizados |
| `estado.json` | Contagens, norma mais recente de cada índice e commit do original sincronizado |
| `historico/AAAA-MM-DD.md` | O que mudou em cada atualização semanal |
| `gerar_indice.py` | Gera tudo acima (`python3 -I _vigencia/gerar_indice.py`) |
| `sincronizar.sh` | Traz as novidades de `ctresb/leis` para o fork, preservando esta pasta |

## Lacunas conhecidas

- Não há índice de `reguladores/` nem de `municipais/` (em SC o acervo tem só três municípios, sem Blumenau).
- Não há TJSC no acervo de jurisprudência: pesquisar direto no portal do tribunal.
- O acervo depende do ritmo do projeto original: a data da norma mais recente, acima, mostra o atraso.

## Núcleo

<!-- NUCLEO:INICIO -->
| Área | Norma | Status | Texto | Baixado em | Caminho |
| --- | --- | --- | --- | --- | --- |
| Constituição | Constituição Federal de 1988 | `VIGENTE_COMPILADA` | compilada (texto vigente) |  | `constituicao.md` |
| Civil | Código Civil (Lei 10.406/2002) | `VIGENTE_COMPILADA` | compilada (texto vigente) | 2026-10-13 | `federal/leis-ordinarias/2002/lei-10406-2002-01-10.md` |
| Processo civil | CPC (Lei 13.105/2015) | `VIGENTE_COMPILADA` | compilada (texto vigente) | 2026-10-13 | `federal/leis-ordinarias/2015/lei-13105-2015-03-16.md` |
| Consumidor | CDC (Lei 8.078/1990) | `VIGENTE_COMPILADA` | compilada (texto vigente) | 2026-10-13 | `federal/leis-ordinarias/1990/lei-8078-1990-09-11.md` |
| Consumidor | Superendividamento (Lei 14.181/2021, altera o CDC) | `VIGENTE_ORIGINAL` | original | 2026-10-13 | `federal/leis-ordinarias/2021/lei-14181-2021-07-01.md` |
| Juizados | Juizados Especiais (Lei 9.099/1995) | `VIGENTE_COMPILADA` | compilada (texto vigente) | 2026-10-13 | `federal/leis-ordinarias/1995/lei-9099-1995-09-26.md` |
| Juizados | JEF (Lei 10.259/2001) | `VIGENTE_COMPILADA` | compilada (texto vigente) | 2026-10-13 | `federal/leis-ordinarias/2001/lei-10259-2001-07-12.md` |
| Juizados | Juizados da Fazenda Pública (Lei 12.153/2009) | `VIGENTE_ORIGINAL` | original | 2026-10-13 | `federal/leis-ordinarias/2009/lei-12153-2009-12-22.md` |
| Digital | LGPD (Lei 13.709/2018) | `VIGENTE_COMPILADA` | compilada (texto vigente) | 2026-10-13 | `federal/leis-ordinarias/2018/lei-13709-2018-08-14.md` |
| Digital | Marco Civil da Internet (Lei 12.965/2014) | `VIGENTE_COMPILADA` | compilada (texto vigente) | 2026-10-13 | `federal/leis-ordinarias/2014/lei-12965-2014-04-23.md` |
| Digital | Lei 12.737/2012 (delitos informáticos) | `VIGENTE_ORIGINAL` | original | 2026-10-13 | `federal/leis-ordinarias/2012/lei-12737-2012-11-30.md` |
| Digital | Direitos Autorais (Lei 9.610/1998) | `VIGENTE_COMPILADA` | compilada (texto vigente) | 2026-10-13 | `federal/leis-ordinarias/1998/lei-9610-1998-02-19.md` |
| Digital | Propriedade Industrial (Lei 9.279/1996) | `VIGENTE_COMPILADA` | compilada (texto vigente) | 2026-10-13 | `federal/leis-ordinarias/1996/lei-9279-1996-05-14.md` |
| Digital | Lei do Software (Lei 9.609/1998) | `VIGENTE_ORIGINAL` | republicação/retificação | 2026-10-13 | `federal/leis-ordinarias/1998/lei-9609-1998-02-19.md` |
| Processo | Processo eletrônico (Lei 11.419/2006) | `VIGENTE_COMPILADA` | compilada (texto vigente) | 2026-10-13 | `federal/leis-ordinarias/2006/lei-11419-2006-12-19.md` |
| Processo | Assistência judiciária (Lei 1.060/1950) | `VIGENTE_COMPILADA` | compilada (texto vigente) | 2026-10-13 | `federal/leis-ordinarias/1950/lei-1060-1950-02-05.md` |
| Processo | Mandado de segurança (Lei 12.016/2009) | `VIGENTE_COMPILADA` | compilada (texto vigente) | 2026-10-13 | `federal/leis-ordinarias/2009/lei-12016-2009-08-07.md` |
| Processo | Ação civil pública (Lei 7.347/1985) | `VIGENTE_COMPILADA` | compilada (texto vigente) | 2026-10-13 | `federal/leis-ordinarias/1985/lei-7347-1985-07-24.md` |
| Processo | Execução fiscal (Lei 6.830/1980) | `VIGENTE_COMPILADA` | compilada (texto vigente) | 2026-10-13 | `federal/leis-ordinarias/1980/lei-6830-1980-09-22.md` |
| Processo | Arbitragem (Lei 9.307/1996) | `VIGENTE_COMPILADA` | compilada (texto vigente) | 2026-10-13 | `federal/leis-ordinarias/1996/lei-9307-1996-09-23.md` |
| Processo | Mediação (Lei 13.140/2015) | `VIGENTE_COMPILADA` | compilada (texto vigente) | 2026-10-13 | `federal/leis-ordinarias/2015/lei-13140-2015-06-26.md` |
| Geral | LINDB (DL 4.657/1942) | `VIGENTE_COMPILADA` | compilada (texto vigente) | 2026-10-13 | `federal/decretos-lei/1942/del-4657-1942-09-04.md` |
| Geral | Estatuto da Advocacia (Lei 8.906/1994) | `VIGENTE_COMPILADA` | compilada (texto vigente) | 2026-10-13 | `federal/leis-ordinarias/1994/lei-8906-1994-07-04.md` |
| Civil | Juros e correção (Lei 14.905/2024) | `VIGENTE_ORIGINAL` | original | 2026-10-13 | `federal/leis-ordinarias/2024/lei-14905-2024-06-28.md` |
| Civil | Locações (Lei 8.245/1991) | `VIGENTE_COMPILADA` | compilada (texto vigente) | 2026-10-13 | `federal/leis-ordinarias/1991/lei-8245-1991-10-18.md` |
| Civil | Bem de família (Lei 8.009/1990) | `VIGENTE_COMPILADA` | compilada (texto vigente) | 2026-10-13 | `federal/leis-ordinarias/1990/lei-8009-1990-03-29.md` |
| Civil | Registros Públicos (Lei 6.015/1973) | `VIGENTE_COMPILADA` | compilada (texto vigente) | 2026-10-13 | `federal/leis-ordinarias/1973/lei-6015-1973-12-31.md` |
| Civil | Recuperação e falência (Lei 11.101/2005) | `VIGENTE_COMPILADA` | compilada (texto vigente) | 2026-10-13 | `federal/leis-ordinarias/2005/lei-11101-2005-02-09.md` |
| Bancário | Sistema Financeiro Nacional (Lei 4.595/1964) | `VIGENTE_COMPILADA` | compilada (texto vigente) | 2026-10-13 | `federal/leis-ordinarias/1964/lei-4595-1964-12-31.md` |
| Bancário | Cédula de Crédito Bancário (Lei 10.931/2004) | `VIGENTE_COMPILADA` | compilada (texto vigente) | 2026-10-13 | `federal/leis-ordinarias/2004/lei-10931-2004-08-02.md` |
| Bancário | Alienação fiduciária de móveis (DL 911/1969) | `VIGENTE_COMPILADA` | compilada (texto vigente) | 2026-10-13 | `federal/decretos-lei/1969/del-911-1969-10-01.md` |
| Bancário | Alienação fiduciária de imóveis (Lei 9.514/1997) | `VIGENTE_COMPILADA` | compilada (texto vigente) | 2026-10-13 | `federal/leis-ordinarias/1997/lei-9514-1997-11-20.md` |
| Bancário | Consignado (Lei 10.820/2003) | `VIGENTE_COMPILADA` | compilada (texto vigente) | 2026-10-13 | `federal/leis-ordinarias/2003/lei-10820-2003-12-17.md` |
| Previdenciário | Benefícios da Previdência (Lei 8.213/1991) | `VIGENTE_COMPILADA` | compilada (texto vigente) | 2026-10-13 | `federal/leis-ordinarias/1991/lei-8213-1991-07-24.md` |
| Família | ECA (Lei 8.069/1990) | `VIGENTE_COMPILADA` | compilada (texto vigente) | 2026-10-13 | `federal/leis-ordinarias/1990/lei-8069-1990-07-13.md` |
| Família | Alimentos (Lei 5.478/1968) | `VIGENTE_COMPILADA` | compilada (texto vigente) | 2026-10-13 | `federal/leis-ordinarias/1968/lei-5478-1968-07-25.md` |
| Família | Maria da Penha (Lei 11.340/2006) | `VIGENTE_COMPILADA` | compilada (texto vigente) | 2026-10-13 | `federal/leis-ordinarias/2006/lei-11340-2006-08-07.md` |
| Família | Estatuto da Pessoa Idosa (Lei 10.741/2003) | `VIGENTE_COMPILADA` | compilada (texto vigente) | 2026-10-13 | `federal/leis-ordinarias/2003/lei-10741-2003-10-01.md` |
| Família | Estatuto da Pessoa com Deficiência (Lei 13.146/2015) | `VIGENTE_COMPILADA` | compilada (texto vigente) | 2026-10-13 | `federal/leis-ordinarias/2015/lei-13146-2015-07-06.md` |
| Penal | Código Penal (DL 2.848/1940) | `VIGENTE_COMPILADA` | compilada (texto vigente) | 2026-10-13 | `federal/decretos-lei/1940/del-2848-1940-12-07.md` |
| Penal | CPP (DL 3.689/1941) | `VIGENTE_COMPILADA` | compilada (texto vigente) | 2026-10-13 | `federal/decretos-lei/1941/del-3689-1941-10-03.md` |
| Penal | Lei de Execução Penal (Lei 7.210/1984) | `VIGENTE_COMPILADA` | compilada (texto vigente) | 2026-10-13 | `federal/leis-ordinarias/1984/lei-7210-1984-07-11.md` |
| Penal | Lei de Drogas (Lei 11.343/2006) | `VIGENTE_COMPILADA` | compilada (texto vigente) | 2026-10-13 | `federal/leis-ordinarias/2006/lei-11343-2006-08-23.md` |
| Trabalho | CLT (DL 5.452/1943) | `VIGENTE_COMPILADA` | compilada (texto vigente) | 2026-10-13 | `federal/decretos-lei/1943/del-5452-1943-05-01.md` |
| Tributário | CTN (Lei 5.172/1966) | `VIGENTE_COMPILADA` | compilada (texto vigente) | 2026-10-13 | `federal/leis-ordinarias/1966/lei-5172-1966-10-25.md` |
| Trânsito | CTB (Lei 9.503/1997) | `VIGENTE_COMPILADA` | compilada (texto vigente) | 2026-10-13 | `federal/leis-ordinarias/1997/lei-9503-1997-09-23.md` |
| SC | Constituição do Estado de SC | `VIGENTE_ANOTADA` | Texto anotado da ALESC, atualizado até EC 101/2026, conform… | 2026-10-15 | `estaduais/SC/constituicao/sem-ano/ce-sn-sem-ano-id52785.md` |
| SC | Regimento de Custas e Emolumentos (LC/SC 156/1997) | `VIGENTE_ANOTADA` | texto anotado da ALESC | 2026-10-13 | `estaduais/SC/leis-complementares/1997/lc-156-1997-id11927.md` |
| SC | Taxa de Serviços Judiciais (Lei/SC 17.654/2018) | `VIGENTE_ANOTADA` | texto anotado da ALESC | 2026-10-13 | `estaduais/SC/leis-ordinarias/2018/lei-17654-2018-id20339.md` |
<!-- NUCLEO:FIM -->
