package main
import ("fmt";"net/http";"os";"strings")
func main(){ for _,m := range []string{"GET","POST"} { p := "/login"; var body *strings.Reader = strings.NewReader("")
 if m=="POST" { p="/api/session"; body=strings.NewReader("u=lab") }
 req,_ := http.NewRequest(m,"http://127.0.0.1:18001"+p,body)
 req.Header.Set("Authorization","Bearer LAB-FAKE"); req.Header.Set("Cookie","sid=LAB-FAKE"); req.Header.Set("X-Api-Key","LAB-FAKE"); req.Header.Set("X-Lab-Client","go-net/http")
 r,err := http.DefaultClient.Do(req); if err!=nil { fmt.Fprintln(os.Stderr,err); continue }; fmt.Println(m, r.Request.URL.Host, r.StatusCode) } }
