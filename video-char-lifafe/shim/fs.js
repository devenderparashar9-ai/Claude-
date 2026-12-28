const N=window.CLIPN||{};module.exports={existsSync:()=>true,readdirSync:p=>p.endsWith('/clips/f')?Object.keys(N):Array(N[p.split('/').pop()]).fill(0)};
