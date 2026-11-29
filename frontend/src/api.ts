import {z} from 'zod';
export const classification=z.enum(['suspicious','likely_benign','inconclusive']);
export const report=z.object({run_id:z.string().uuid(),scope:z.object({start:z.string(),end:z.string(),limit:z.number()}),assessment:z.object({classification,findings:z.array(z.object({incident_id:z.string(),rule:z.string(),technique:z.string().nullable(),evidence_ids:z.array(z.string().uuid())}))}),evidence_ids:z.array(z.string().uuid()),trace:z.array(z.string()),status:z.enum(['complete','inconclusive']),recommendation:z.string()});
export type Report=z.infer<typeof report>;
export const event=z.object({event_id:z.string().uuid(),timestamp:z.string(),category:z.string(),action:z.string(),outcome:z.string(),host:z.string(),message:z.string()}).passthrough();
export const overview=z.object({events:z.number(),investigations:z.number(),classifications:z.record(z.string(), z.number())});
export const history=z.object({items:z.array(report),total:z.number()});
export const evaluation=z.array(z.object({scenario:z.string(),expected:classification,baseline:classification,agent:classification}));
export async function request<T>(path:string,schema:z.ZodType<T>,body?:unknown):Promise<T>{
 const response=await fetch(path,{method:body===undefined?'GET':'POST',headers:body===undefined?{}:{'Content-Type':'application/json'},body:body===undefined?undefined:JSON.stringify(body),signal:AbortSignal.timeout(30000),credentials:'same-origin'});
 if(!response.ok)throw new Error(`Request failed (${response.status})`);
 return schema.parse(await response.json());
}
