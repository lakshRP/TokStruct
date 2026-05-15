# TokStruct Final Demo

Demo input: `examples/nested_profile.json`

## Original JSON

```json
{
  "user": {
    "id": 7,
    "name": "Lin",
    "flags": {
      "admin": false,
      "beta": true
    }
  },
  "events": [
    "login",
    "upload",
    null
  ]
}
```

## Encoded Output

```text
@{admin,beta,events,flags,id,name,user}<#2=['login';'upload';n];#6=<#3=<#0=f;#1=t>;#4=7;#5='Lin'>>
```

## Decoded Output

```json
{
  "events": [
    "login",
    "upload",
    null
  ],
  "user": {
    "flags": {
      "admin": false,
      "beta": true
    },
    "id": 7,
    "name": "Lin"
  }
}
```

Note: object key order may be canonicalized by schema index; the decoded value is structurally equal.

## Token Stats

Measured with `tokstruct stats examples/nested_profile.json --tokenizers rough char wordpiece`.

| Tokenizer | Raw | Encoded | Savings | Savings % |
|---|---:|---:|---:|---:|
| rough | 42 | 24 | 18 | 42.86% |
| char | 169 | 98 | 71 | 42.01% |
| wordpiece | 55 | 64 | -9 | -16.36% |
