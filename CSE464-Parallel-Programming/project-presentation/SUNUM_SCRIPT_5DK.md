# CSE464 · 5 Dakikalık Sunum

Ezberleme. Her slaytta ana fikri bil, cümleleri kendi ağzına göre değiştir. **GEÇ** yazan slaytta konuşma, hemen ilerle.

---

## 1 · Kapak

> Hi everyone, I'm Ümmügülsün, Group 13. So, my project takes an image and finds the edges in it. It does that in three steps, and I wrote the whole thing three times: once normally, once with OpenMP and once with MPI. Then I tried to understand why they run at different speeds.

## 2 · Result first

> Let me just start with the numbers. The normal version needs about 22 milliseconds for a 4K image. With OpenMP and eight threads, it's down to 5.6, so almost four times faster. MPI got to 2.77 at best. And before anything else, I checked that the parallel versions give exactly the same image as the serial one. They do, every single pixel.

## 3 · Pipeline

> The three steps are pretty simple. First I make the image grey. Then Sobel looks at each pixel and its neighbours and decides how strong the edge is there. That's the matrix multiplication part. And last, I keep only the strong edges and make everything else black.

## 4 · My photo

> I didn't want to trust just one picture, so I also took a photo with my phone. It's about three times bigger, and I got almost the same results.

## 5 · GEÇ

## 6 · Data dependencies

> Before writing any parallel code, I asked: what does each pixel need? For the grey step and the last step, a pixel only needs itself. Sobel also needs the row above and the row below. So I just cut the image into horizontal strips, one strip per worker. The only things they need to share are the border rows and two numbers.

## 7 · GEÇ

## 8 · OpenMP

> OpenMP was honestly the easy part. I put one line, parallel for, above each loop, and each thread works on its own rows, so they never write to the same place. For the maximum and the edge count I used reduction. And I tried both static and dynamic scheduling, which turned out to matter a lot, I'll come back to that.

## 9 · MPI

> MPI took much more work, because nothing is shared. The main process sends each process its strip with Scatterv. Then neighbours swap their border rows with Send and Recv. I had to be careful here, otherwise two processes wait for each other forever. So the lower rank always sends first. After that, Reduce and Bcast give everyone the maximum, and Gatherv puts the image back together.

## 10 · GEÇ

## 11 · Environment

> Now, this slide is actually the key to everything. I ran it on my MacBook with an M2 chip, and it has four fast cores and four slow cores. I didn't think about this at first, but it explains most of my results.

## 12 · Tables

> These are the tables in the format you asked for. I'll go to the charts, they're easier to read.

## 13 · GEÇ

## 14 · Speedup and efficiency

> Up to four workers, everything looks great, OpenMP is around 90 percent efficient. Then from four to eight, it suddenly gets much worse. And that's exactly the slow cores: workers five to eight have to run on them.

## 15 · GEÇ

## 16 · Which stage

> Not every step got faster the same way. Sobel did really well, almost four times with four threads, because it does a lot of math. The grey step only got about two and a half. It barely does any math, it mostly moves data around, and memory just can't go faster.

## 17 · Scheduling

> This was my favourite result. With eight threads, dynamic is about nine percent faster than static. With static, every thread gets the same amount of work, so the fast cores finish and then just sit there waiting. With dynamic, they simply grab more work.

## 18 · MPI communication

> And this is why MPI loses. With eight processes, communication goes up to about twelve milliseconds, that's most of the time. The whole image goes through one process, and the fast ones keep waiting for the slow ones.

## 19 · Scalability

> I also checked this with the Karp–Flatt metric. It tells me the problem isn't serial code, it's overhead that gets bigger when I add more workers.

## 20 · Conclusion

> So, what did I learn? On one computer, OpenMP is the better choice, it's simpler and it doesn't copy data. Steps with lots of math scale well, memory-heavy ones don't. And if your cores aren't all the same, use dynamic scheduling. Next, I'd like to try mixing MPI and OpenMP together.

## 21 · Thank you

> That's it, thank you. Happy to answer your questions.
