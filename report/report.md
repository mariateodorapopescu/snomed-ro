# Raport (max 4 pagini): codare SNOMED CT pe text clinic romanesc

## 1. Problema si constrangerile
*(ce se cere; regula de 5% in auto; offline; un cod omis e pierdut)*

## 2. Detalii despre date
*(tabelul din `notebooks/01_eda.ipynb`, sectiunea 8; cele 15 concepte absente din dev; text sintetic din sabloane)*

## 3. Sistemul
*(schema nivelurilor 0/1; de ce: concepte noi, specificitate, assertion cu scope; ce am respins si de ce)*

## 4. Evaluare
*(split-uri: CV pe grupuri de sabloane, leave-concept-out; metrici pe triple; calibrare; curba acoperire vs eroare cu intervale Wilson; ablatii)*

## 5. Rezultate asteptate pe setul ascuns
*(interval + justificare, din schema cea mai pesimista)*

## 6. Unde greseste
*(15-20 de erori reale, grupate)*

## 7. Setarea reala
*(documente intregi, 350.000 de concepte (retrieval ANN + ierarhie), securitate/offline, licentiere SNOMED in Romania, evaluare cu clinicieni)*

## 8. Resurse, licente, instrumente AI
*(ce date/ponderi, de unde; ce asistent AI si pentru ce)*

## 9. Ce as face mai departe
